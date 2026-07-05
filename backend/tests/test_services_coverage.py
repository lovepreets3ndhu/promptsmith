"""Unit tests for service modules to satisfy coverage requirements."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from models.database import Base, Output, Prompt, PromptVersion, Run
from providers.base import ProviderResult
from services import database as database_service
from services import export as export_service
from services import llm_factory
from services import prompts as prompts_service
from services import scoring as scoring_service


@pytest.mark.asyncio
async def test_database_persist_and_fetch_runs() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        prompt = Prompt(name="P", category="", description="")
        session.add(prompt)
        await session.flush()
        version = PromptVersion(
            prompt_id=prompt.id,
            version_number=1,
            system_prompt="s",
            human_prompt="h",
            variables=[],
        )
        session.add(version)
        await session.flush()

        run_id = database_service.new_run_id()
        output_id = database_service.new_output_id()
        await database_service.persist_run_and_outputs(
            session=session,
            run_id=run_id,
            prompt_id=prompt.id,
            version_id=version.id,
            variable_values={"a": "b"},
            models_used=["groq"],
            outputs=[
                {
                    "id": output_id,
                    "run_id": run_id,
                    "model_name": "groq",
                    "output_text": "text",
                    "response_time_ms": 10,
                    "auto_score": 8.0,
                    "score_breakdown": {"relevance": 8.0},
                }
            ],
        )

        runs = await database_service.get_runs_for_prompt(session, prompt.id)
        assert len(runs) == 1
        assert runs[0]["outputs"][0]["model_name"] == "groq"

        updated = await database_service.update_output_score(session, output_id, 4.0)
        assert updated["manual_score"] == 4.0

        with pytest.raises(ValueError, match="Output not found"):
            await database_service.update_output_score(session, "missing", 3.0)

    await engine.dispose()


def test_database_extract_and_resolve_variables() -> None:
    names = database_service.extract_variables(
        "Hello {{name}}",
        "Again {{name}} and {{place}}",
    )
    assert names == ["name", "place"]
    resolved = database_service.resolve_variables(
        "Hi {{name}} in {{place}}",
        {"name": "Ann", "place": "NYC"},
    )
    assert resolved == "Hi Ann in NYC"
    with pytest.raises(ValueError, match="Missing value"):
        database_service.resolve_variables("{{x}}", {})


def test_export_generate_snippets() -> None:
    snippets = export_service.generate_snippets(
        system_prompt="Sys {{role}}",
        human_prompt="Human {{user}}",
        model="llama3-70b-8192",
        variable_values={"role": "bot", "user": "Ann"},
    )
    assert "bot" in snippets["python"]
    assert "Ann" in snippets["typescript"]
    assert "llama3-70b-8192" in snippets["curl"]


def test_llm_factory_providers(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {"GEMINI_API_KEY": "k", "COHERE_API_KEY": "k"})
    assert llm_factory.get_llm("groq").model_name is not None
    assert llm_factory.get_llm("gemini") is not None
    assert llm_factory.get_llm("cohere") is not None
    with pytest.raises(ValueError, match="Unsupported provider"):
        llm_factory.get_llm("unknown")


def test_llm_factory_missing_api_keys(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {}, clear=True)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        llm_factory.get_llm("gemini")
    with pytest.raises(ValueError, match="COHERE_API_KEY"):
        llm_factory.get_llm("cohere")


def test_scoring_helpers_and_average() -> None:
    breakdown = scoring_service._parse_score_json(
        '{"relevance": 11, "clarity": -1, "completeness": "bad"}'
    )
    assert breakdown is not None
    assert breakdown["relevance"] == 10.0
    assert breakdown["clarity"] == 0.0
    assert breakdown["completeness"] == 0.0
    assert scoring_service._parse_score_json("not json") is None
    assert scoring_service._parse_score_json("[1, 2, 3]") is None
    assert scoring_service.average_score(breakdown) == pytest.approx(10 / 3)


@pytest.mark.asyncio
async def test_scoring_score_output_success(mocker: pytest.MockFixture) -> None:
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = MagicMock(
        content='{"relevance": 8, "clarity": 7, "completeness": 9}'
    )
    mocker.patch("services.scoring.get_llm", return_value=mock_llm)
    result = await scoring_service.score_output("output", "prompt")
    assert result["relevance"] == 8.0


@pytest.mark.asyncio
async def test_scoring_score_output_empty_and_failure(
    mocker: pytest.MockFixture,
) -> None:
    assert await scoring_service.score_output("", "prompt") == {
        "relevance": 0.0,
        "clarity": 0.0,
        "completeness": 0.0,
    }
    mocker.patch("services.scoring.get_llm", side_effect=RuntimeError("fail"))
    result = await scoring_service.score_output("text", "prompt")
    assert result["relevance"] == 0.0


@pytest.mark.asyncio
async def test_scoring_unparseable_json(mocker: pytest.MockFixture) -> None:
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = MagicMock(content="invalid")
    mocker.patch("services.scoring.get_llm", return_value=mock_llm)
    result = await scoring_service.score_output("output", "prompt")
    assert result["relevance"] == 0.0


@pytest.mark.asyncio
async def test_prompts_service_crud() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        created = await prompts_service.create_prompt(
            session=session,
            name="Unit Test Prompt",
            category="qa",
            description="desc",
            system_prompt="sys {{x}}",
            human_prompt="human {{x}}",
        )
        prompt_id = str(created["prompt"]["id"])
        all_prompts = await prompts_service.get_all_prompts(session)
        assert len(all_prompts) == 1

        detail = await prompts_service.get_prompt_with_latest(session, prompt_id)
        assert detail["latest_version"]["version_number"] == 1

        saved = await prompts_service.save_version(
            session=session,
            prompt_id=prompt_id,
            system_prompt="sys2",
            human_prompt="human2",
            tag="stable",
        )
        assert saved["version"]["version_number"] == 2

        versions = await prompts_service.get_versions(session, prompt_id)
        assert len(versions) == 2

        await prompts_service.delete_prompt(session, prompt_id)
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.get_prompt_with_latest(session, prompt_id)

    await engine.dispose()


def test_prompts_validation_helpers() -> None:
    with pytest.raises(prompts_service.PromptValidationError):
        prompts_service.validate_prompt_name("  ")
    with pytest.raises(prompts_service.PromptValidationError):
        prompts_service.validate_human_prompt("  ")
    assert prompts_service.validate_category(None) == ""
    assert prompts_service.validate_variables(["ok", "bad-name", "ok"]) == ["ok"]


@pytest.mark.asyncio
async def test_prompts_duplicate_name_and_not_found() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        await prompts_service.create_prompt(
            session=session,
            name="Dup",
            category="",
            description="",
            system_prompt="s",
            human_prompt="h",
        )
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.create_prompt(
                session=session,
                name="Dup",
                category="",
                description="",
                system_prompt="s",
                human_prompt="h",
            )
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.get_prompt_with_latest(session, "missing")
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.get_versions(session, "missing")
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.save_version(
                session=session,
                prompt_id="missing",
                system_prompt="s",
                human_prompt="h",
            )
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.delete_prompt(session, "missing")

    await engine.dispose()


@pytest.mark.asyncio
async def test_prompt_with_no_versions_raises() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        prompt = Prompt(name="Empty", category="", description="")
        session.add(prompt)
        await session.commit()
        with pytest.raises(prompts_service.PromptValidationError):
            await prompts_service.get_prompt_with_latest(session, prompt.id)

    await engine.dispose()


def test_new_run_and_output_ids_are_unique() -> None:
    assert database_service.new_run_id() != database_service.new_output_id()


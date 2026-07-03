"""Comprehensive Prompt Builder QA validation."""

from __future__ import annotations

import asyncio
import os
import re
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(__file__))

_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_]\w*$")
_VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def extract_variables_frontend_style(*texts: str) -> list[str]:
    """Mirror frontend extractVariables (before identifier filter)."""
    seen: set[str] = set()
    result: list[str] = []
    for text in texts:
        for match in _VARIABLE_PATTERN.finditer(text):
            name = match.group(1)
            if name not in seen:
                seen.add(name)
                result.append(name)
    return result


def validate_variables_backend(variables: list[str]) -> list[str]:
    unique: list[str] = []
    seen: set[str] = set()
    for var in variables:
        if var in seen:
            continue
        if not _IDENTIFIER_PATTERN.match(var):
            continue
        seen.add(var)
        unique.append(var)
    return unique


def test_variable_detection() -> None:
    assert extract_variables_frontend_style("Hello {{topic}}") == ["topic"]
    assert extract_variables_frontend_style("{{topic}}\n{{language}}") == [
        "topic",
        "language",
    ]
    assert extract_variables_frontend_style("{{topic}}\n{{topic}}") == ["topic"]
    assert extract_variables_frontend_style("{") == []
    assert extract_variables_frontend_style("{{}}") == []
    assert extract_variables_frontend_style("{{ topic }}") == []
    assert extract_variables_frontend_style("{{topic-name}}") == []

    filtered = validate_variables_backend(
        extract_variables_frontend_style("{{topic}}", "{{1bad}}", "{{_ok}}")
    )
    assert filtered == ["topic", "_ok"]
    print("PASS: variable detection")


def test_variable_performance() -> None:
    text = "\n".join(f"{{{{var_{i}}}}}" for i in range(100))
    start = time.perf_counter()
    for _ in range(100):
        extract_variables_frontend_style(text)
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert elapsed_ms < 500, f"Variable extraction too slow: {elapsed_ms:.1f}ms"
    print(f"PASS: variable performance ({elapsed_ms:.1f}ms for 100x100 vars)")


async def test_service_layer() -> None:
    from sqlalchemy import event, select
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from models.database import Base, Output, Prompt, PromptVersion, Run, _enable_sqlite_foreign_keys
    from services.prompts import (
        PromptValidationError,
        create_prompt,
        delete_prompt,
        get_prompt_with_latest,
        get_versions,
        save_version,
    )

    db_url = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(db_url, echo=False)
    event.listen(engine.sync_engine, "connect", _enable_sqlite_foreign_keys)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        created = await create_prompt(
            session=session,
            name="QA Prompt",
            category="test",
            description="",
            system_prompt="",
            human_prompt="Write about {{topic}} in {{language}}",
        )
        prompt_id = str(created["prompt"]["id"])
        assert created["version"]["version_number"] == 1
        assert created["version"]["variables"] == ["topic", "language"]

        v2 = await save_version(
            session=session,
            prompt_id=prompt_id,
            system_prompt="You are helpful.",
            human_prompt="Explain {{topic}}",
        )
        assert v2["version"]["version_number"] == 2

        v3 = await save_version(
            session=session,
            prompt_id=prompt_id,
            system_prompt="You are helpful.",
            human_prompt="Summarize {{topic}}",
        )
        assert v3["version"]["version_number"] == 3

        versions = await get_versions(session, prompt_id)
        assert len(versions) == 3
        assert versions[0]["version_number"] == 3
        assert versions[2]["human_prompt"] == "Write about {{topic}} in {{language}}"

        detail = await get_prompt_with_latest(session, prompt_id)
        assert detail["latest_version"]["version_number"] == 3

        version_id = str(versions[1]["id"])
        run = Run(
            prompt_id=prompt_id,
            version_id=version_id,
            variable_values={"topic": "AI", "language": "English"},
            models_used=["groq"],
        )
        session.add(run)
        await session.flush()
        session.add(
            Output(
                run_id=run.id,
                model_name="groq",
                output_text="test output",
                response_time_ms=100,
            )
        )
        await session.commit()

        await delete_prompt(session, prompt_id)

        for model in (Prompt, PromptVersion, Run, Output):
            result = await session.execute(select(model))
            assert result.scalars().all() == [], f"Orphan rows in {model.__tablename__}"

        try:
            await get_prompt_with_latest(session, prompt_id)
            raise AssertionError("Expected not found")
        except PromptValidationError as exc:
            assert exc.field == "id"

    await engine.dispose()
    print("PASS: service layer (versioning, cascade delete)")


async def test_api_endpoints() -> None:
    from httpx import ASGITransport, AsyncClient
    from sqlalchemy import event
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from main import app
    from models.database import Base, _enable_sqlite_foreign_keys, get_session

    db_url = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(db_url, echo=False)
    event.listen(engine.sync_engine, "connect", _enable_sqlite_foreign_keys)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        bad_create = await client.post(
            "/api/prompts",
            json={
                "name": "",
                "category": "",
                "description": "",
                "system_prompt": "",
                "human_prompt": "Hello",
            },
        )
        assert bad_create.status_code == 422

        no_human = await client.post(
            "/api/prompts",
            json={
                "name": "No Human",
                "category": "",
                "description": "",
                "system_prompt": "",
                "human_prompt": "   ",
            },
        )
        assert no_human.status_code == 422

        create_resp = await client.post(
            "/api/prompts",
            json={
                "name": "API Test",
                "category": "qa",
                "description": "",
                "system_prompt": "System {{role}}",
                "human_prompt": "Human {{topic}} 🎉 unicode",
            },
        )
        assert create_resp.status_code == 201, create_resp.text
        body = create_resp.json()
        prompt_id = body["prompt"]["id"]
        assert body["version"]["version_number"] == 1
        assert body["version"]["variables"] == ["role", "topic"]

        list_resp = await client.get("/api/prompts")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        get_resp = await client.get(f"/api/prompts/{prompt_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["latest_version"]["human_prompt"].endswith("unicode")

        fake_id = str(uuid.uuid4())
        not_found = await client.get(f"/api/prompts/{fake_id}")
        assert not_found.status_code == 404

        bad_id = await client.get("/api/prompts/not-a-uuid")
        assert bad_id.status_code == 404

        save_resp = await client.put(
            f"/api/prompts/{prompt_id}/versions",
            json={"system_prompt": "Updated", "human_prompt": "New {{topic}}"},
        )
        assert save_resp.status_code == 200
        assert save_resp.json()["version"]["version_number"] == 2

        versions_resp = await client.get(f"/api/prompts/{prompt_id}/versions")
        assert versions_resp.status_code == 200
        assert len(versions_resp.json()) == 2

        versions_missing = await client.get(f"/api/prompts/{fake_id}/versions")
        assert versions_missing.status_code == 404

        dup_resp = await client.post(
            "/api/prompts",
            json={
                "name": "api test",
                "category": "",
                "description": "",
                "system_prompt": "",
                "human_prompt": "Duplicate name",
            },
        )
        assert dup_resp.status_code == 422

        large_prompt = "x" * 15000 + " {{topic}}"
        large_resp = await client.post(
            "/api/prompts",
            json={
                "name": "Large Prompt",
                "category": "",
                "description": "",
                "system_prompt": large_prompt,
                "human_prompt": "ok",
            },
        )
        assert large_resp.status_code == 201

        delete_resp = await client.delete(f"/api/prompts/{prompt_id}")
        assert delete_resp.status_code == 204

        delete_again = await client.delete(f"/api/prompts/{prompt_id}")
        assert delete_again.status_code == 404

        malformed = await client.post("/api/prompts", json={"name": "bad"})
        assert malformed.status_code == 422

    app.dependency_overrides.clear()
    await engine.dispose()
    print("PASS: API endpoints")


async def main() -> None:
    test_variable_detection()
    test_variable_performance()
    await test_service_layer()
    await test_api_endpoints()
    print("\nAll Prompt Builder QA validations passed.")


if __name__ == "__main__":
    asyncio.run(main())

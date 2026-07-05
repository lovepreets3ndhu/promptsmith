"""Direct router helper tests for full coverage."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from models.database import Base
from routers import runs as runs_router
from services import prompts as prompts_service
from services.prompts import PromptValidationError


def test_parse_score_breakdown_dict_passthrough() -> None:
    data = {"relevance": 1.0}
    assert runs_router._parse_score_breakdown(data) == data


def test_parse_score_breakdown_invalid_json_returns_none() -> None:
    assert runs_router._parse_score_breakdown("{bad json") is None
    assert runs_router._parse_score_breakdown('["not", "dict"]') is None
    assert runs_router._parse_score_breakdown(42) is None


@pytest.mark.asyncio
async def test_rescore_outputs_skips_non_dict_and_empty_text() -> None:
    result: dict[str, object] = {
        "outputs": [
            "not-a-dict",
            {
                "model_name": "groq",
                "output_text": "   ",
                "error": None,
            },
            {
                "model_name": 123,
                "output_text": "valid",
            },
        ]
    }
    with patch.object(
        runs_router,
        "score_output",
        new=AsyncMock(
            return_value={
                "relevance": 1.0,
                "clarity": 1.0,
                "completeness": 1.0,
                "overall": 1.0,
                "judge_model": "judge",
            }
        ),
    ) as mock_score:
        await runs_router._rescore_outputs(result, "sys", "human")
    assert mock_score.await_count == 1


@pytest.mark.asyncio
async def test_rescore_outputs_no_outputs_list() -> None:
    await runs_router._rescore_outputs({"outputs": "invalid"}, "sys", "human")


@pytest.mark.asyncio
async def test_rescore_outputs_skips_error_outputs() -> None:
    result: dict[str, object] = {
        "outputs": [
            {
                "model_name": "groq",
                "output_text": "text",
                "error": "failed",
            }
        ]
    }
    with patch.object(
        runs_router,
        "score_output",
        new=AsyncMock(),
    ) as mock_score:
        await runs_router._rescore_outputs(result, "sys", "human")
    mock_score.assert_not_called()


@pytest.mark.asyncio
async def test_name_exists_with_exclude_id() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        created = await prompts_service.create_prompt(
            session=session,
            name="Unique",
            category="",
            description="",
            system_prompt="s",
            human_prompt="h",
        )
        prompt_id = str(created["prompt"]["id"])
        exists = await prompts_service._name_exists(
            session,
            "Unique",
            exclude_id=prompt_id,
        )
        assert exists is False
        exists_same = await prompts_service._name_exists(session, "Unique")
        assert exists_same is True

    await engine.dispose()


@pytest.mark.asyncio
async def test_get_prompt_validation_error_non_id_field(
    client: AsyncClient,
    mocker: pytest.MockFixture,
) -> None:
    mocker.patch(
        "routers.prompts.get_prompt_with_latest",
        side_effect=PromptValidationError("human_prompt", "bad"),
    )
    response = await client.get("/api/prompts/some-id")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_save_version_validation_error_non_id_field(
    client: AsyncClient,
    created_prompt: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    mocker.patch(
        "routers.prompts.save_version",
        side_effect=PromptValidationError("human_prompt", "bad"),
    )
    response = await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={"system_prompt": "s", "human_prompt": "h"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_runs_endpoint(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    prompt_id = sample_run_payload["prompt_id"]
    response = await client.get(f"/api/runs/{prompt_id}")
    assert response.status_code == 200
    assert len(response.json()) >= 1

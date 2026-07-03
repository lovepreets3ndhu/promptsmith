"""Validation script for LangGraph run workflow."""

from __future__ import annotations

import asyncio
import os
import sys
import uuid
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure backend is on path when run as script
sys.path.insert(0, os.path.dirname(__file__))


def test_imports() -> None:
    from main import app  # noqa: F401
    from graph.builder import build_run_graph  # noqa: F401
    from graph.nodes import execute_models_node, resolve_variables_node  # noqa: F401
    from providers.registry import get_provider  # noqa: F401
    from services.llm_factory import get_llm  # noqa: F401
    from services.scoring import score_output  # noqa: F401
    from services.database import resolve_variables  # noqa: F401
    print("PASS: imports")


def test_graph_compilation() -> None:
    from dependencies import get_compiled_graph

    graph = get_compiled_graph()
    assert graph is not None
    print("PASS: graph compilation")


def test_variable_substitution() -> None:
    from services.database import resolve_variables

    result = resolve_variables(
        "Hello {{name}}, welcome to {{place}}.",
        {"name": "Alice", "place": "Promptsmith"},
    )
    assert result == "Hello Alice, welcome to Promptsmith."
    print("PASS: variable substitution")


def test_scoring_parse() -> None:
    from services.scoring import _parse_score_json

    parsed = _parse_score_json('{"relevance": 8, "clarity": 7, "completeness": 9}')
    assert parsed is not None
    assert parsed["relevance"] == 8.0
    print("PASS: scoring parse")


async def test_parallel_execution_and_failure_handling() -> None:
    from providers.base import ProviderResult
    from graph.nodes import execute_models_node

    async def mock_run_ok(*_args, **_kwargs):
        return ProviderResult(model_name="groq", output_text="ok", response_time_ms=10)

    async def mock_run_fail(*_args, **_kwargs):
        return ProviderResult(
            model_name="gemini",
            output_text="",
            response_time_ms=5,
            error="API down",
        )

    with patch("graph.nodes.get_provider") as mock_get:
        groq_provider = MagicMock()
        groq_provider.run = AsyncMock(side_effect=mock_run_ok)
        gemini_provider = MagicMock()
        gemini_provider.run = AsyncMock(side_effect=mock_run_fail)

        def side_effect(name: str):
            return {"groq": groq_provider, "gemini": gemini_provider}[name]

        mock_get.side_effect = side_effect

        state = {
            "models": ["groq", "gemini"],
            "resolved_system": "sys",
            "resolved_human": "human",
            "temperature": 0.5,
            "max_tokens": 100,
        }
        result = await execute_models_node(state)
        results = result["execution_results"]
        assert len(results) == 2
        assert results[0].output_text == "ok"
        assert results[1].error == "API down"
    print("PASS: parallel execution and failure handling")


async def test_full_graph_with_mocks() -> None:
    from graph.context import GraphSessionContext
    from dependencies import get_compiled_graph
    from providers.base import ProviderResult
    from sqlalchemy.ext.asyncio import AsyncSession

    session = AsyncMock(spec=AsyncSession)
    session.commit = AsyncMock()

    async def mock_provider_run(*_args, **_kwargs):
        return ProviderResult(model_name="groq", output_text="test output", response_time_ms=42)

    with (
        patch("graph.nodes.get_provider") as mock_get,
        patch("services.scoring.get_llm") as mock_llm,
    ):
        provider = MagicMock()
        provider.run = AsyncMock(side_effect=mock_provider_run)
        mock_get.return_value = provider

        mock_chat = MagicMock()
        mock_response = MagicMock()
        mock_response.content = '{"relevance": 7, "clarity": 8, "completeness": 6}'
        mock_chat.ainvoke = AsyncMock(return_value=mock_response)
        mock_llm.return_value = mock_chat

        graph = get_compiled_graph()
        run_id = str(uuid.uuid4())
        result = await graph.ainvoke(
            {
                "prompt_id": "p1",
                "version_id": "v1",
                "system_prompt": "You are helpful.",
                "human_prompt": "Say hi to {{name}}.",
                "variable_values": {"name": "World"},
                "models": ["groq"],
                "temperature": 0.7,
                "max_tokens": 256,
            },
            context=GraphSessionContext(session=session),
        )

        assert "response" in result
        assert result["response"]["run_id"]
        assert len(result["response"]["outputs"]) == 1
        assert result["response"]["outputs"][0]["output_text"] == "test output"
        session.commit.assert_awaited_once()
    print("PASS: full graph with mocks (persist + response)")


def test_endpoints_registered() -> None:
    from main import app

    paths = {route.path for route in app.routes if hasattr(route, "path")}
    assert "/api/runs" in paths
    assert "/api/runs/{prompt_id}" in paths
    assert "/api/health" in paths
    print("PASS: endpoints registered")


def test_response_schemas() -> None:
    from schemas.runs import CreateRunResponse, OutputResponse

    payload = CreateRunResponse.model_validate(
        {
            "run_id": "r1",
            "outputs": [
                {
                    "id": "o1",
                    "run_id": "r1",
                    "model_name": "groq",
                    "output_text": "hi",
                    "response_time_ms": 10,
                    "manual_score": None,
                    "auto_score": 7.0,
                    "score_breakdown": {
                        "relevance": 7.0,
                        "clarity": 7.0,
                        "completeness": 7.0,
                    },
                }
            ],
        }
    )
    assert isinstance(payload.outputs[0], OutputResponse)
    print("PASS: response schemas")


async def main() -> None:
    test_imports()
    test_graph_compilation()
    test_variable_substitution()
    test_scoring_parse()
    await test_parallel_execution_and_failure_handling()
    await test_full_graph_with_mocks()
    test_endpoints_registered()
    test_response_schemas()
    print("\nAll validation checks passed.")


if __name__ == "__main__":
    asyncio.run(main())

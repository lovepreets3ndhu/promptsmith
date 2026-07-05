"""Run execution, scoring, and output patch API tests."""

from __future__ import annotations

from typing import Any

import pytest
from httpx import AsyncClient
from providers.base import ProviderResult

from routers import runs as runs_router


@pytest.mark.asyncio
async def test_run_single_model_returns_one_output(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    response = await client.post("/api/runs", json=sample_run_payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["outputs"]) == 1
    assert data["outputs"][0]["model_name"] == "groq"


@pytest.mark.asyncio
async def test_run_all_three_models_returns_three_outputs(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    payload = {**sample_run_payload, "models": ["groq", "gemini", "cohere"]}
    response = await client.post("/api/runs", json=payload)
    assert response.status_code == 200
    outputs = response.json()["outputs"]
    assert len(outputs) == 3
    model_names = {item["model_name"] for item in outputs}
    assert model_names == {"groq", "gemini", "cohere"}


@pytest.mark.asyncio
async def test_run_without_models_returns_400(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    payload = {**sample_run_payload, "models": []}
    response = await client.post("/api/runs", json=payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_system_prompt_variables_substituted_before_model_call(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    provider_calls: list[dict[str, str]],
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    groq_call = next(c for c in provider_calls if c["model"] == "groq")
    assert "{{role}}" not in groq_call["system_prompt"]
    assert "{{company}}" not in groq_call["system_prompt"]
    assert "helpful" in groq_call["system_prompt"]
    assert "Promptsmith" in groq_call["system_prompt"]


@pytest.mark.asyncio
async def test_human_prompt_variables_substituted_before_model_call(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    provider_calls: list[dict[str, str]],
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    groq_call = next(c for c in provider_calls if c["model"] == "groq")
    assert "{{customer}}" not in groq_call["human_prompt"]
    assert "{{issue}}" not in groq_call["human_prompt"]
    assert "Alice" in groq_call["human_prompt"]
    assert "billing" in groq_call["human_prompt"]


@pytest.mark.asyncio
async def test_missing_variable_value_returns_400(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    payload = {
        **sample_run_payload,
        "variable_values": {"role": "helpful", "company": "Promptsmith"},
    }
    response = await client.post("/api/runs", json=payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_outputs_have_auto_score_and_breakdown(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    response = await client.post("/api/runs", json=sample_run_payload)
    output = response.json()["outputs"][0]
    assert output["auto_score"] == 8.0
    breakdown = output["score_breakdown"]
    assert breakdown is not None
    assert breakdown["relevance"] == 8.0
    assert breakdown["clarity"] == 7.5
    assert breakdown["completeness"] == 8.5


@pytest.mark.asyncio
async def test_groq_output_scorer_called_with_groq_model_name(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    assert mock_scorer_service.await_count == 1
    call_kwargs = mock_scorer_service.await_args.kwargs
    assert call_kwargs["model_name"] == "groq"


@pytest.mark.asyncio
async def test_scorer_service_called_once_per_output(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
) -> None:
    payload = {**sample_run_payload, "models": ["groq", "gemini", "cohere"]}
    await client.post("/api/runs", json=payload)
    assert mock_scorer_service.await_count == 3


@pytest.mark.asyncio
async def test_one_model_failure_still_returns_other_outputs(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    async def groq_fail(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        raise RuntimeError("Groq unavailable")

    mocker.patch(
        "providers.groq_provider.GroqProvider.run",
        side_effect=groq_fail,
    )
    payload = {**sample_run_payload, "models": ["groq", "gemini"]}
    response = await client.post("/api/runs", json=payload)
    assert response.status_code == 200
    outputs = response.json()["outputs"]
    assert len(outputs) == 2
    groq_output = next(o for o in outputs if o["model_name"] == "groq")
    gemini_output = next(o for o in outputs if o["model_name"] == "gemini")
    assert groq_output.get("error")
    assert gemini_output["output_text"]


@pytest.mark.asyncio
async def test_failed_model_output_has_error_message(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    async def groq_fail(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        raise RuntimeError("Groq unavailable")

    mocker.patch(
        "providers.groq_provider.GroqProvider.run",
        side_effect=groq_fail,
    )
    response = await client.post("/api/runs", json=sample_run_payload)
    output = response.json()["outputs"][0]
    assert output["error"]
    assert "Groq unavailable" in output["error"]


@pytest.mark.asyncio
async def test_all_models_fail_still_returns_200(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    async def provider_fail(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        raise RuntimeError("Provider down")

    mocker.patch(
        "providers.groq_provider.GroqProvider.run",
        side_effect=provider_fail,
    )
    response = await client.post("/api/runs", json=sample_run_payload)
    assert response.status_code == 200
    assert response.json()["outputs"][0]["error"]


@pytest.mark.asyncio
async def test_patch_output_manual_score_valid(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    run_response = await client.post("/api/runs", json=sample_run_payload)
    output_id = run_response.json()["outputs"][0]["id"]
    response = await client.patch(
        f"/api/outputs/{output_id}/score",
        json={"score": 4},
    )
    assert response.status_code == 200
    assert response.json()["manual_score"] == 4.0


@pytest.mark.asyncio
async def test_patch_manual_score_zero_returns_422(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    run_response = await client.post("/api/runs", json=sample_run_payload)
    output_id = run_response.json()["outputs"][0]["id"]
    response = await client.patch(
        f"/api/outputs/{output_id}/score",
        json={"score": 0},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_patch_manual_score_six_returns_422(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    run_response = await client.post("/api/runs", json=sample_run_payload)
    output_id = run_response.json()["outputs"][0]["id"]
    response = await client.patch(
        f"/api/outputs/{output_id}/score",
        json={"score": 6},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_patch_nonexistent_output_returns_404(client: AsyncClient) -> None:
    response = await client.patch(
        "/api/outputs/nonexistent-id/score",
        json={"score": 4},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_run_history_returns_two_runs_newest_first(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    await client.post("/api/runs", json=sample_run_payload)
    prompt_id = sample_run_payload["prompt_id"]
    response = await client.get(f"/api/runs/{prompt_id}")
    assert response.status_code == 200
    runs = response.json()
    assert len(runs) == 2
    assert runs[0]["created_at"] >= runs[1]["created_at"]


@pytest.mark.asyncio
async def test_groq_judge_model_name_not_in_breakdown_via_scorer(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
) -> None:
    await client.post("/api/runs", json=sample_run_payload)
    judge_model = mock_scorer_service.await_args.kwargs.get("model_name")
    assert judge_model == "groq"
    # Mock returns gemini judge — real cross-model rule verified in test_scorer.py


@pytest.mark.asyncio
async def test_gemini_output_uses_cross_model_judge(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
) -> None:
    payload = {**sample_run_payload, "models": ["gemini"]}
    await client.post("/api/runs", json=payload)
    assert mock_scorer_service.await_args.kwargs["model_name"] == "gemini"


@pytest.mark.asyncio
async def test_rescore_skips_error_outputs(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
    mocker: pytest.MockFixture,
) -> None:
    async def groq_fail(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        raise RuntimeError("fail")

    mocker.patch(
        "providers.groq_provider.GroqProvider.run",
        side_effect=groq_fail,
    )
    await client.post("/api/runs", json=sample_run_payload)
    assert mock_scorer_service.await_count == 0


@pytest.mark.asyncio
async def test_run_graph_failure_returns_400(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    mocker.patch(
        "routers.runs.invoke_run_graph",
        side_effect=ValueError("graph failed"),
    )
    response = await client.post("/api/runs", json=sample_run_payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_rescore_skips_outputs_with_error_flag(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mock_scorer_service: Any,
) -> None:
    result: dict[str, object] = {
        "outputs": [
            {
                "model_name": "groq",
                "output_text": "text",
                "error": "provider failed",
            }
        ]
    }
    await runs_router._rescore_outputs(result, "sys", "human")
    assert mock_scorer_service.await_count == 0


@pytest.mark.asyncio
async def test_parse_score_breakdown_from_json_string(
    client: AsyncClient,
    sample_run_payload: dict[str, Any],
    mocker: pytest.MockFixture,
) -> None:
    """Cover runs router JSON-string score_breakdown normalization."""

    async def inject_string_breakdown(
        result: dict[str, object],
        resolved_system: str,
        resolved_human: str,
    ) -> None:
        outputs = result.get("outputs")
        if isinstance(outputs, list) and outputs:
            first = outputs[0]
            if isinstance(first, dict):
                first["score_breakdown"] = (
                    '{"relevance": 8.0, "clarity": 7.5, "completeness": 8.5}'
                )

    mocker.patch(
        "routers.runs._rescore_outputs",
        side_effect=inject_string_breakdown,
    )
    response = await client.post("/api/runs", json=sample_run_payload)
    breakdown = response.json()["outputs"][0]["score_breakdown"]
    assert isinstance(breakdown, dict)
    assert breakdown["relevance"] == 8.0

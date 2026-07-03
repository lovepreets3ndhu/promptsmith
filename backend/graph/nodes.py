import asyncio
import logging

from langgraph.runtime import Runtime

from graph.context import GraphSessionContext, get_session_from_runtime
from graph.state import RunState
from providers.base import ProviderResult
from providers.registry import get_provider
from services.database import new_output_id, new_run_id, persist_run_and_outputs, resolve_variables
from services.scoring import average_score, score_output

logger = logging.getLogger(__name__)


async def resolve_variables_node(state: RunState) -> dict[str, object]:
    variable_values = state.get("variable_values", {})
    resolved_system = resolve_variables(state["system_prompt"], variable_values)
    resolved_human = resolve_variables(state["human_prompt"], variable_values)
    original_prompt = f"System: {resolved_system}\n\nUser: {resolved_human}"

    return {
        "resolved_system": resolved_system,
        "resolved_human": resolved_human,
        "original_prompt": original_prompt,
        "run_id": new_run_id(),
    }


async def execute_models_node(state: RunState) -> dict[str, object]:
    models = state.get("models", [])
    resolved_system = state["resolved_system"]
    resolved_human = state["resolved_human"]
    temperature = state.get("temperature", 0.7)
    max_tokens = state.get("max_tokens", 1024)

    async def run_one(model_key: str) -> ProviderResult:
        try:
            provider = get_provider(model_key)
            return await provider.run(
                resolved_system,
                resolved_human,
                temperature,
                max_tokens,
            )
        except Exception as exc:
            logger.error("Provider %s failed: %s", model_key, exc)
            return ProviderResult(
                model_name=model_key,
                output_text="",
                response_time_ms=0,
                error=str(exc),
            )

    results = await asyncio.gather(*(run_one(model) for model in models))
    return {"execution_results": list(results)}


async def score_outputs_node(state: RunState) -> dict[str, object]:
    run_id = state["run_id"]
    original_prompt = state["original_prompt"]
    execution_results = state.get("execution_results", [])

    scored: list[dict[str, object]] = []
    for result in execution_results:
        output_id = new_output_id()
        if result.error:
            scored.append(
                {
                    "id": output_id,
                    "run_id": run_id,
                    "model_name": result.model_name,
                    "output_text": "",
                    "response_time_ms": result.response_time_ms,
                    "manual_score": None,
                    "auto_score": 0.0,
                    "score_breakdown": {
                        "relevance": 0.0,
                        "clarity": 0.0,
                        "completeness": 0.0,
                    },
                    "error": result.error,
                }
            )
            continue

        breakdown = await score_output(result.output_text, original_prompt)
        auto_score = average_score(breakdown)
        scored.append(
            {
                "id": output_id,
                "run_id": run_id,
                "model_name": result.model_name,
                "output_text": result.output_text,
                "response_time_ms": result.response_time_ms,
                "manual_score": None,
                "auto_score": auto_score,
                "score_breakdown": breakdown,
            }
        )

    return {"scored_outputs": scored}


async def persist_run_node(
    state: RunState,
    runtime: Runtime[GraphSessionContext],
) -> dict[str, object]:
    session = get_session_from_runtime(runtime)
    scored_outputs = state.get("scored_outputs", [])

    await persist_run_and_outputs(
        session=session,
        run_id=state["run_id"],
        prompt_id=state["prompt_id"],
        version_id=state["version_id"],
        variable_values=state.get("variable_values", {}),
        models_used=state.get("models", []),
        outputs=scored_outputs,
    )

    return {}


async def return_response_node(state: RunState) -> dict[str, object]:
    scored_outputs = state.get("scored_outputs", [])
    response_outputs: list[dict[str, object]] = []
    for item in scored_outputs:
        entry: dict[str, object] = {
            "id": item["id"],
            "run_id": item["run_id"],
            "model_name": item["model_name"],
            "output_text": item["output_text"],
            "response_time_ms": item["response_time_ms"],
            "manual_score": item.get("manual_score"),
            "auto_score": item.get("auto_score"),
            "score_breakdown": item.get("score_breakdown"),
        }
        if item.get("error"):
            entry["error"] = item["error"]
        response_outputs.append(entry)

    return {
        "response": {
            "run_id": state["run_id"],
            "outputs": response_outputs,
        }
    }

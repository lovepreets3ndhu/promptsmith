import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_compiled_graph, invoke_run_graph
from models.database import get_session
from schemas.runs import CreateRunRequest, CreateRunResponse, RunListItem
from services.database import get_runs_for_prompt, resolve_variables
from services.scorer_service import score_output

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/runs", tags=["runs"])


def _parse_score_breakdown(value: object) -> dict[str, object] | None:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return None
        if isinstance(parsed, dict):
            return parsed
    return None


async def _rescore_outputs(
    result: dict[str, object],
    resolved_system: str,
    resolved_human: str,
) -> None:
    outputs = result.get("outputs")
    if not isinstance(outputs, list):
        return

    for output in outputs:
        if not isinstance(output, dict):
            continue
        if output.get("error"):
            continue

        output_text = output.get("output_text")
        if not isinstance(output_text, str) or not output_text.strip():
            continue

        model_name = output.get("model_name")
        if not isinstance(model_name, str):
            model_name = ""

        scores = await score_output(
            output_text=output_text,
            system_prompt=resolved_system,
            human_prompt=resolved_human,
            model_name=model_name,
        )

        output["auto_score"] = scores["overall"]
        output["score_breakdown"] = {
            "relevance": scores["relevance"],
            "clarity": scores["clarity"],
            "completeness": scores["completeness"],
            "judge_model": scores["judge_model"],
        }


@router.post("", response_model=CreateRunResponse)
async def post_run(
    body: CreateRunRequest,
    session: AsyncSession = Depends(get_session),
    _graph: CompiledStateGraph = Depends(get_compiled_graph),
) -> CreateRunResponse:
    if not body.models:
        raise HTTPException(status_code=400, detail="At least one model is required")

    try:
        result = await invoke_run_graph(
            session=session,
            state_input={
                "prompt_id": body.prompt_id,
                "version_id": body.version_id,
                "system_prompt": body.system_prompt,
                "human_prompt": body.human_prompt,
                "variable_values": body.variable_values,
                "models": body.models,
                "temperature": body.temperature,
                "max_tokens": body.max_tokens,
            },
        )
    except ValueError as exc:
        logger.warning("Run creation failed: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    resolved_system = resolve_variables(body.system_prompt, body.variable_values)
    resolved_human = resolve_variables(body.human_prompt, body.variable_values)
    await _rescore_outputs(result, resolved_system, resolved_human)

    outputs = result.get("outputs")
    if isinstance(outputs, list):
        for output in outputs:
            if isinstance(output, dict) and output.get("score_breakdown") is not None:
                parsed = _parse_score_breakdown(output["score_breakdown"])
                if parsed is not None:
                    output["score_breakdown"] = parsed

    return CreateRunResponse.model_validate(result)


@router.get("/{prompt_id}", response_model=list[RunListItem])
async def list_runs(
    prompt_id: str,
    session: AsyncSession = Depends(get_session),
) -> list[RunListItem]:
    runs = await get_runs_for_prompt(session, prompt_id)
    return [RunListItem.model_validate(run) for run in runs]

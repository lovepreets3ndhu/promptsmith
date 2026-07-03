import logging

from fastapi import APIRouter, Depends, HTTPException
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_compiled_graph, invoke_run_graph
from models.database import get_session
from schemas.runs import CreateRunRequest, CreateRunResponse, RunListItem
from services.database import get_runs_for_prompt

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/runs", tags=["runs"])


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

    return CreateRunResponse.model_validate(result)


@router.get("/{prompt_id}", response_model=list[RunListItem])
async def list_runs(
    prompt_id: str,
    session: AsyncSession = Depends(get_session),
) -> list[RunListItem]:
    runs = await get_runs_for_prompt(session, prompt_id)
    return [RunListItem.model_validate(run) for run in runs]

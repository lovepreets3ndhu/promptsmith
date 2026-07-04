import re
import uuid
from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import Output, Run

_VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def extract_variables(*texts: str) -> list[str]:
    """Extract unique {{variable}} names in order of first appearance."""
    seen: set[str] = set()
    result: list[str] = []
    for text in texts:
        for match in _VARIABLE_PATTERN.finditer(text):
            name = match.group(1)
            if name not in seen:
                seen.add(name)
                result.append(name)
    return result


def resolve_variables(template: str, values: dict[str, str]) -> str:
    def replacer(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            raise ValueError(f"Missing value for variable: {key}")
        return values[key]

    return _VARIABLE_PATTERN.sub(replacer, template)


class ScoredOutput(TypedDict, total=False):
    id: str
    run_id: str
    model_name: str
    output_text: str
    response_time_ms: int
    manual_score: float | None
    auto_score: float | None
    score_breakdown: dict[str, float]
    error: str | None


async def persist_run_and_outputs(
    session: AsyncSession,
    run_id: str,
    prompt_id: str,
    version_id: str,
    variable_values: dict[str, str],
    models_used: list[str],
    outputs: list[ScoredOutput],
) -> None:
    """Persist one run and all outputs in a single transaction."""
    run = Run(
        id=run_id,
        prompt_id=prompt_id,
        version_id=version_id,
        variable_values=variable_values,
        models_used=models_used,
    )
    session.add(run)

    for item in outputs:
        output = Output(
            id=item["id"],
            run_id=run_id,
            model_name=item["model_name"],
            output_text=item["output_text"],
            response_time_ms=item["response_time_ms"],
            manual_score=item.get("manual_score"),
            auto_score=item.get("auto_score"),
            score_breakdown=item.get("score_breakdown"),
        )
        session.add(output)

    await session.commit()


async def get_runs_for_prompt(
    session: AsyncSession,
    prompt_id: str,
) -> list[dict[str, object]]:
    result = await session.execute(
        select(Run)
        .where(Run.prompt_id == prompt_id)
        .order_by(Run.created_at.desc())
        .limit(20)
    )
    runs = result.scalars().all()

    response: list[dict[str, object]] = []
    for run in runs:
        outputs_result = await session.execute(
            select(Output).where(Output.run_id == run.id)
        )
        outputs = outputs_result.scalars().all()
        response.append(
            {
                "id": run.id,
                "prompt_id": run.prompt_id,
                "version_id": run.version_id,
                "variable_values": run.variable_values,
                "models_used": run.models_used,
                "created_at": run.created_at.isoformat(),
                "outputs": [
                    {
                        "id": output.id,
                        "run_id": output.run_id,
                        "model_name": output.model_name,
                        "output_text": output.output_text,
                        "response_time_ms": output.response_time_ms,
                        "manual_score": output.manual_score,
                        "auto_score": output.auto_score,
                        "score_breakdown": output.score_breakdown,
                        "created_at": output.created_at.isoformat(),
                    }
                    for output in outputs
                ],
            }
        )

    return response


def new_run_id() -> str:
    return str(uuid.uuid4())


def new_output_id() -> str:
    return str(uuid.uuid4())


async def update_output_score(
    session: AsyncSession,
    output_id: str,
    score: float,
) -> dict[str, object]:
    result = await session.execute(
        select(Output).where(Output.id == output_id)
    )
    output = result.scalar_one_or_none()
    if output is None:
        raise ValueError("Output not found")

    output.manual_score = score
    await session.commit()
    await session.refresh(output)

    return {
        "id": output.id,
        "manual_score": output.manual_score,
    }

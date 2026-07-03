import json
import logging
import re
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage

from services.llm_factory import get_llm

logger = logging.getLogger(__name__)


class ScoreBreakdown(TypedDict):
    relevance: float
    clarity: float
    completeness: float


_ZERO_SCORE: ScoreBreakdown = {
    "relevance": 0.0,
    "clarity": 0.0,
    "completeness": 0.0,
}

_SCORING_SYSTEM = (
    "You are an expert prompt-output evaluator. "
    "Score the model output against the original prompt on three dimensions. "
    "Return ONLY valid JSON with no markdown and no extra keys. "
    'Format: {"relevance": <0-10>, "clarity": <0-10>, "completeness": <0-10>}'
)

_JSON_PATTERN = re.compile(r"\{[^{}]*\}", re.DOTALL)


def _clamp_score(value: object) -> float:
    if not isinstance(value, (int, float)):
        return 0.0
    return max(0.0, min(10.0, float(value)))


def _parse_score_json(raw: str) -> ScoreBreakdown | None:
    candidates = [raw.strip()]
    match = _JSON_PATTERN.search(raw)
    if match:
        candidates.append(match.group(0))

    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue
        return {
            "relevance": _clamp_score(data.get("relevance")),
            "clarity": _clamp_score(data.get("clarity")),
            "completeness": _clamp_score(data.get("completeness")),
        }
    return None


def average_score(breakdown: ScoreBreakdown) -> float:
    return (breakdown["relevance"] + breakdown["clarity"] + breakdown["completeness"]) / 3.0


async def score_output(output_text: str, original_prompt: str) -> ScoreBreakdown:
    """Score any model output using Groq via LangChain (provider-agnostic input)."""
    if not output_text.strip():
        return dict(_ZERO_SCORE)

    scoring_prompt = (
        f"Original prompt:\n{original_prompt}\n\n"
        f"Model output:\n{output_text}\n\n"
        "Return ONLY the JSON object."
    )

    try:
        llm = get_llm("groq", temperature=0.0, max_tokens=256)
        response = await llm.ainvoke(
            [
                SystemMessage(content=_SCORING_SYSTEM),
                HumanMessage(content=scoring_prompt),
            ]
        )
        content = response.content
        raw = content if isinstance(content, str) else str(content)
        parsed = _parse_score_json(raw)
        if parsed is None:
            logger.warning("Failed to parse scoring JSON: %s", raw)
            return dict(_ZERO_SCORE)
        return parsed
    except Exception as exc:
        logger.error("Scoring failed: %s", exc)
        return dict(_ZERO_SCORE)

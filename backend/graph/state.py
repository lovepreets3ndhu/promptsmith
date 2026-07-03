from typing import Any, TypedDict

from providers.base import ProviderResult


class ModelOutputState(TypedDict, total=False):
    id: str
    run_id: str
    model_name: str
    output_text: str
    response_time_ms: int
    manual_score: float | None
    auto_score: float | None
    score_breakdown: dict[str, float]
    error: str | None


class RunState(TypedDict, total=False):
    prompt_id: str
    version_id: str
    system_prompt: str
    human_prompt: str
    variable_values: dict[str, str]
    models: list[str]
    temperature: float
    max_tokens: int
    resolved_system: str
    resolved_human: str
    original_prompt: str
    run_id: str
    execution_results: list[ProviderResult]
    scored_outputs: list[ModelOutputState]
    response: dict[str, Any]

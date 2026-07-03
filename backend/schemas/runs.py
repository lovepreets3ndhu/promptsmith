from pydantic import BaseModel, Field


class CreateRunRequest(BaseModel):
    prompt_id: str
    version_id: str
    system_prompt: str
    human_prompt: str
    variable_values: dict[str, str] = Field(default_factory=dict)
    models: list[str]
    temperature: float = 0.7
    max_tokens: int = 1024


class ScoreBreakdownResponse(BaseModel):
    relevance: float
    clarity: float
    completeness: float


class OutputResponse(BaseModel):
    id: str
    run_id: str
    model_name: str
    output_text: str
    response_time_ms: int
    manual_score: float | None
    auto_score: float | None
    score_breakdown: ScoreBreakdownResponse | None
    error: str | None = None


class CreateRunResponse(BaseModel):
    run_id: str
    outputs: list[OutputResponse]


class RunOutputItem(BaseModel):
    id: str
    run_id: str
    model_name: str
    output_text: str
    response_time_ms: int
    manual_score: float | None
    auto_score: float | None
    score_breakdown: ScoreBreakdownResponse | None
    created_at: str


class RunListItem(BaseModel):
    id: str
    prompt_id: str
    version_id: str
    variable_values: dict[str, str]
    models_used: list[str]
    created_at: str
    outputs: list[RunOutputItem]

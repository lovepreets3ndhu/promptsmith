from pydantic import BaseModel, Field


class UpdateScoreRequest(BaseModel):
    score: float = Field(ge=1, le=5)


class UpdateScoreResponse(BaseModel):
    id: str
    manual_score: float

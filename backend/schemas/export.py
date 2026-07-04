from pydantic import BaseModel, Field


class ExportSnippetRequest(BaseModel):
    system_prompt: str
    human_prompt: str
    model: str = Field(default="llama3-70b-8192")
    variable_values: dict[str, str] = Field(default_factory=dict)


class ExportSnippetResponse(BaseModel):
    python: str
    typescript: str
    curl: str

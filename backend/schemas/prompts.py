from pydantic import BaseModel, Field


class ValidationErrorItem(BaseModel):
    field: str
    message: str


class ValidationErrorResponse(BaseModel):
    errors: list[ValidationErrorItem]


class CreatePromptRequest(BaseModel):
    name: str
    category: str = ""
    description: str = ""
    system_prompt: str = ""
    human_prompt: str


class SaveVersionRequest(BaseModel):
    system_prompt: str = ""
    human_prompt: str
    tag: str = ""


class PromptResponse(BaseModel):
    id: str
    name: str
    category: str
    description: str
    created_at: str
    updated_at: str


class PromptVersionResponse(BaseModel):
    id: str
    prompt_id: str
    version_number: int
    tag: str
    system_prompt: str
    human_prompt: str
    variables: list[str]
    created_at: str


class CreatePromptResponse(BaseModel):
    prompt: PromptResponse
    version: PromptVersionResponse


class PromptDetailResponse(BaseModel):
    prompt: PromptResponse
    latest_version: PromptVersionResponse


class SaveVersionResponse(BaseModel):
    prompt: PromptResponse
    version: PromptVersionResponse


class UpdateVersionTagRequest(BaseModel):
    tag: str = Field(min_length=1, max_length=100)

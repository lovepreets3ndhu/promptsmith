from fastapi import APIRouter

from schemas.export import ExportSnippetRequest, ExportSnippetResponse
from services.export import generate_snippets

router = APIRouter(prefix="/export", tags=["export"])


@router.post("/snippet", response_model=ExportSnippetResponse)
async def post_export_snippet(body: ExportSnippetRequest) -> ExportSnippetResponse:
    snippets = generate_snippets(
        system_prompt=body.system_prompt,
        human_prompt=body.human_prompt,
        model=body.model,
        variable_values=body.variable_values,
    )
    return ExportSnippetResponse.model_validate(snippets)

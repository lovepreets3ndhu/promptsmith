import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_session
from schemas.prompts import (
    CreatePromptRequest,
    CreatePromptResponse,
    PromptDetailResponse,
    PromptResponse,
    PromptVersionResponse,
    SaveVersionRequest,
    SaveVersionResponse,
    UpdateVersionTagRequest,
    ValidationErrorItem,
    ValidationErrorResponse,
)
from services.prompts import (
    PromptValidationError,
    create_prompt,
    delete_prompt,
    get_all_prompts,
    get_prompt_with_latest,
    get_versions,
    save_version,
    update_version_tag,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/prompts", tags=["prompts"])


def _validation_http_exception(exc: PromptValidationError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=ValidationErrorResponse(
            errors=[ValidationErrorItem(field=exc.field, message=exc.message)]
        ).model_dump(),
    )


@router.post("", response_model=CreatePromptResponse, status_code=status.HTTP_201_CREATED)
async def post_prompt(
    body: CreatePromptRequest,
    session: AsyncSession = Depends(get_session),
) -> CreatePromptResponse:
    try:
        result = await create_prompt(
            session=session,
            name=body.name,
            category=body.category,
            description=body.description,
            system_prompt=body.system_prompt,
            human_prompt=body.human_prompt,
        )
    except PromptValidationError as exc:
        raise _validation_http_exception(exc) from exc

    return CreatePromptResponse.model_validate(result)


@router.get("", response_model=list[PromptResponse])
async def list_prompts(
    session: AsyncSession = Depends(get_session),
) -> list[PromptResponse]:
    prompts = await get_all_prompts(session)
    return [PromptResponse.model_validate(p) for p in prompts]


@router.get("/{prompt_id}", response_model=PromptDetailResponse)
async def get_prompt(
    prompt_id: str,
    session: AsyncSession = Depends(get_session),
) -> PromptDetailResponse:
    try:
        result = await get_prompt_with_latest(session, prompt_id)
    except PromptValidationError as exc:
        status_code = (
            status.HTTP_404_NOT_FOUND
            if exc.field == "id"
            else status.HTTP_422_UNPROCESSABLE_ENTITY
        )
        if status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status_code, detail=exc.message) from exc
        raise _validation_http_exception(exc) from exc

    return PromptDetailResponse.model_validate(result)


@router.get("/{prompt_id}/versions", response_model=list[PromptVersionResponse])
async def list_versions(
    prompt_id: str,
    session: AsyncSession = Depends(get_session),
) -> list[PromptVersionResponse]:
    try:
        versions = await get_versions(session, prompt_id)
    except PromptValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc
    return [PromptVersionResponse.model_validate(v) for v in versions]


@router.put("/{prompt_id}/versions", response_model=SaveVersionResponse)
async def put_version(
    prompt_id: str,
    body: SaveVersionRequest,
    session: AsyncSession = Depends(get_session),
) -> SaveVersionResponse:
    try:
        result = await save_version(
            session=session,
            prompt_id=prompt_id,
            system_prompt=body.system_prompt,
            human_prompt=body.human_prompt,
            tag=body.tag,
        )
    except PromptValidationError as exc:
        status_code = (
            status.HTTP_404_NOT_FOUND
            if exc.field == "id"
            else status.HTTP_422_UNPROCESSABLE_ENTITY
        )
        if status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status_code, detail=exc.message) from exc
        raise _validation_http_exception(exc) from exc

    return SaveVersionResponse.model_validate(result)


@router.patch(
    "/{prompt_id}/versions/{version_id}/tag",
    response_model=PromptVersionResponse,
)
async def patch_version_tag(
    prompt_id: str,
    version_id: str,
    body: UpdateVersionTagRequest,
    session: AsyncSession = Depends(get_session),
) -> PromptVersionResponse:
    try:
        result = await update_version_tag(
            session=session,
            prompt_id=prompt_id,
            version_id=version_id,
            tag=body.tag,
        )
    except PromptValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc

    return PromptVersionResponse.model_validate(result)


@router.delete("/{prompt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_prompt(
    prompt_id: str,
    session: AsyncSession = Depends(get_session),
) -> None:
    try:
        await delete_prompt(session, prompt_id)
    except PromptValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc

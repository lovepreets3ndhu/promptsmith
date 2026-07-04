import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_session
from schemas.outputs import UpdateScoreRequest, UpdateScoreResponse
from services.database import update_output_score

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/outputs", tags=["outputs"])


@router.patch("/{output_id}/score", response_model=UpdateScoreResponse)
async def patch_output_score(
    output_id: str,
    body: UpdateScoreRequest,
    session: AsyncSession = Depends(get_session),
) -> UpdateScoreResponse:
    try:
        result = await update_output_score(session, output_id, body.score)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return UpdateScoreResponse.model_validate(result)

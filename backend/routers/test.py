import os

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import Output, Prompt, PromptVersion, Run, get_session

router = APIRouter(prefix="/test", tags=["test"])


def _ensure_test_environment() -> None:
    if os.getenv("ENVIRONMENT") != "test":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found",
        )


@router.delete("/reset", status_code=status.HTTP_204_NO_CONTENT)
async def reset_database(
    session: AsyncSession = Depends(get_session),
) -> None:
    _ensure_test_environment()
    await session.execute(delete(Output))
    await session.execute(delete(Run))
    await session.execute(delete(PromptVersion))
    await session.execute(delete(Prompt))
    await session.commit()

from dataclasses import dataclass

from langgraph.runtime import Runtime
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class GraphSessionContext:
    session: AsyncSession


def get_session_from_runtime(runtime: Runtime[GraphSessionContext]) -> AsyncSession:
    return runtime.context.session

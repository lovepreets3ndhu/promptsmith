from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from graph.builder import build_run_graph
from graph.context import GraphSessionContext

_compiled_graph: CompiledStateGraph | None = None


def get_compiled_graph() -> CompiledStateGraph:
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_run_graph()
    return _compiled_graph


async def invoke_run_graph(
    session: AsyncSession,
    state_input: dict[str, object],
) -> dict[str, object]:
    graph = get_compiled_graph()
    result = await graph.ainvoke(
        state_input,
        context=GraphSessionContext(session=session),
    )
    response = result.get("response")
    if not isinstance(response, dict):
        raise ValueError("Graph did not produce a response")
    return response

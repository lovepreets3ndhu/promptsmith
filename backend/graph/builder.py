from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from graph.context import GraphSessionContext
from graph.nodes import (
    execute_models_node,
    persist_run_node,
    resolve_variables_node,
    return_response_node,
    score_outputs_node,
)
from graph.state import RunState


def build_run_graph() -> CompiledStateGraph:
    builder = StateGraph(RunState, context_schema=GraphSessionContext)

    builder.add_node("resolve_variables", resolve_variables_node)
    builder.add_node("execute_models", execute_models_node)
    builder.add_node("score_outputs", score_outputs_node)
    builder.add_node("persist_run", persist_run_node)
    builder.add_node("return_response", return_response_node)

    builder.add_edge(START, "resolve_variables")
    builder.add_edge("resolve_variables", "execute_models")
    builder.add_edge("execute_models", "score_outputs")
    builder.add_edge("score_outputs", "persist_run")
    builder.add_edge("persist_run", "return_response")
    builder.add_edge("return_response", END)

    return builder.compile()

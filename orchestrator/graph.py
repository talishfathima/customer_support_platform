from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from orchestrator.state import OrchestratorState
from orchestrator.nodes.analyzer import analyze_and_plan
from orchestrator.nodes.executor import execute_agents
from orchestrator.nodes.reflection import reflect
from orchestrator.nodes.responder import generate_final_response
from orchestrator.nodes.cannot_handle import cannot_handle
from orchestrator.nodes.default_answer import default_answer

MAX_RETRIES = 2


def route_after_analyze(state: dict) -> str:
    category = state.get("category", "")
    if category == "other":
        return "default_answer"
    if state.get("plan"):
        return "execute"
    return "cannot_handle"


def route_after_reflection(state: dict) -> str:
    if state.get("reflection_passed", True):
        return "respond"
    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "respond"
    return "analyze"


def build_graph():
    graph = StateGraph(OrchestratorState)

    graph.add_node("analyze", analyze_and_plan)
    graph.add_node("execute", execute_agents)
    graph.add_node("reflect", reflect)
    graph.add_node("respond", generate_final_response)
    graph.add_node("cannot_handle", cannot_handle)
    graph.add_node("default_answer", default_answer)

    graph.set_entry_point("analyze")
    graph.add_conditional_edges(
        "analyze",
        route_after_analyze,
        {
            "execute": "execute",
            "cannot_handle": "cannot_handle",
            "default_answer": "default_answer",
        },
    )
    graph.add_edge("cannot_handle", END)
    graph.add_edge("default_answer", END)
    graph.add_edge("execute", "reflect")
    graph.add_conditional_edges(
        "reflect",
        route_after_reflection,
        {"analyze": "analyze", "respond": "respond"},
    )
    graph.add_edge("respond", END)

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)

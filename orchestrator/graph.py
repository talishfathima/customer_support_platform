from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from orchestrator.state import OrchestratorState
from orchestrator.nodes.analyzer import analyze_and_plan
from orchestrator.nodes.executor import execute_agents
from orchestrator.nodes.reflection import reflect
from orchestrator.nodes.responder import generate_final_response

MAX_RETRIES = 2


def route_after_reflection(state: dict) -> str:
    """Conditional routing: loop back to re-plan if reflection fails,
    otherwise move on to the final response."""
    if state.get("reflection_passed", True):
        return "respond"
    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "respond"  # stop looping even if imperfect, avoid infinite retries
    return "analyze"


def build_graph():
    graph = StateGraph(OrchestratorState)

    graph.add_node("analyze", analyze_and_plan)
    graph.add_node("execute", execute_agents)
    graph.add_node("reflect", reflect)
    graph.add_node("respond", generate_final_response)

    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "execute")
    graph.add_edge("execute", "reflect")
    graph.add_conditional_edges(
        "reflect",
        route_after_reflection,
        {"analyze": "analyze", "respond": "respond"},
    )
    graph.add_edge("respond", END)

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
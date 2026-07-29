from typing import TypedDict, Optional
from langgraph.graph import add_messages
from typing_extensions import Annotated


class OrchestratorState(TypedDict):
    customer_id: str
    conversation_id: str
    token: str
    raw_message: str
    plan: list[str]              # which agent(s) to call, decided dynamically
    agent_results: dict          # results keyed by agent name
    draft_response: str
    reflection_passed: bool
    reflection_feedback: str
    retry_count: int
    final_response: str
    history: list[dict]          # conversation history loaded from DB
    category: str                # intent category from analyzer
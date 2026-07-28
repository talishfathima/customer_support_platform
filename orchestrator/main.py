import os
import uuid
import asyncio
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from contextlib import asynccontextmanager

from orchestrator.agent_registry import discover_agents
from orchestrator.graph import build_graph
from shared.conversation.history import save_message, get_history
from shared.agent_registry.db import prune_stale_agents

app = FastAPI(title="Orchestrator")
compiled_graph = None
REDISCOVERY_INTERVAL = 30


class ChatRequest(BaseModel):
    customer_id: str
    message: str
    conversation_id: Optional[str] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global compiled_graph
    discover_agents()
    compiled_graph = build_graph()
    asyncio.create_task(rediscovery_loop())
    asyncio.create_task(prune_loop())
    yield

app.router.lifespan_context = lifespan


async def rediscovery_loop():
    while True:
        await asyncio.sleep(REDISCOVERY_INTERVAL)
        discover_agents()


async def prune_loop():
    while True:
        await asyncio.sleep(REDISCOVERY_INTERVAL)
        prune_stale_agents()


@app.get("/debug/registry")
def debug_registry():
    from orchestrator.agent_registry import AGENT_REGISTRY
    return AGENT_REGISTRY


@app.get("/health")
def health():
    return {"status": "orchestrator is alive"}


@app.post("/chat")
async def chat(request: ChatRequest):
    if request.conversation_id:
        try:
            uuid.UUID(request.conversation_id)
        except ValueError:
            request.conversation_id = None

    conversation_id = request.conversation_id or str(uuid.uuid4())

    save_message(conversation_id, request.customer_id, "user", request.message)

    history = get_history(conversation_id)

    config = {"configurable": {"thread_id": conversation_id}}
    result = await compiled_graph.ainvoke(
        {
            "customer_id": request.customer_id,
            "conversation_id": conversation_id,
            "token": "",
            "raw_message": request.message,
            "retry_count": 0,
            "history": history,
        },
        config=config,
    )

    save_message(
        conversation_id,
        request.customer_id,
        "assistant",
        result["final_response"],
        agent_results=result.get("agent_results"),
    )

    return {
        "response": result["final_response"],
        "plan_used": result["plan"],
        "conversation_id": conversation_id,
    }


if __name__ == "__main__":
    uvicorn.run(
        "orchestrator.main:app",
        host="0.0.0.0",
        port=int(os.getenv("ORCHESTRATOR_PORT", 8001)),
        reload=True,
    )

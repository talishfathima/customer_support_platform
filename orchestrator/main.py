import os
import json
import uuid
import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager

from orchestrator.agent_registry import discover_agents
from orchestrator.graph import build_graph
from shared.conversation.history import save_message, get_history
from shared.agent_registry.db import prune_stale_agents

from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent / ".env")


CUSTOMERS_PATH = Path(__file__).resolve().parent.parent / "data" / "customers.json"

with open(CUSTOMERS_PATH) as f:
    CUSTOMER_MAP = json.load(f)


app = FastAPI(title="Orchestrator")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
compiled_graph = None
REDISCOVERY_INTERVAL = 30


class ChatRequest(BaseModel):
    name: str
    message: str
    conversation_id: str | None = None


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


@app.get("/lookup")
def lookup(name: str):
    customer_id = CUSTOMER_MAP.get(name)
    if customer_id is None:
        raise HTTPException(status_code=404, detail=f"Customer '{name}' not found")
    return {"customer_id": customer_id, "name": name}


@app.post("/chat")
async def chat(request: ChatRequest):
    customer_id = CUSTOMER_MAP.get(request.name)
    if customer_id is None:
        raise HTTPException(status_code=404, detail=f"Customer '{request.name}' not found")

    if request.conversation_id:
        try:
            uuid.UUID(request.conversation_id)
        except ValueError:
            request.conversation_id = None

    conversation_id = request.conversation_id or str(uuid.uuid4())

    save_message(conversation_id, customer_id, "user", request.message)

    history = get_history(conversation_id)

    config = {"configurable": {"thread_id": conversation_id}}
    result = await compiled_graph.ainvoke(
        {
            "customer_id": customer_id,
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
        customer_id,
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

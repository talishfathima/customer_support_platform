import os
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from orchestrator.agent_registry import discover_agents
from orchestrator.graph import build_graph

app = FastAPI(title="Orchestrator")
compiled_graph = None


class ChatRequest(BaseModel):
    customer_id: str
    message: str


@app.get("/debug/registry")
def debug_registry():
    from orchestrator.agent_registry import AGENT_REGISTRY
    return AGENT_REGISTRY


@app.on_event("startup")
async def startup():
    global compiled_graph
    await discover_agents()
    compiled_graph = build_graph()


@app.get("/health")
def health():
    return {"status": "orchestrator is alive"}


@app.post("/chat")
async def chat(request: ChatRequest):
    config = {"configurable": {"thread_id": request.customer_id}}
    result = await compiled_graph.ainvoke(
        {
            "customer_id": request.customer_id,
            "token": "",
            "raw_message": request.message,
            "retry_count": 0,
        },
        config=config,
    )

    return {"response": result["final_response"], "plan_used": result["plan"]}


if __name__ == "__main__":
    uvicorn.run(
        "orchestrator.main:app",
        host="0.0.0.0",
        port=int(os.getenv("ORCHESTRATOR_PORT", 8001)),
        reload=True,
    )
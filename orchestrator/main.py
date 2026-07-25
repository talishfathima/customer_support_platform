import os
import uvicorn
from fastapi import FastAPI, Depends
from pydantic import BaseModel

from shared.auth.jwt_handler import get_current_user
from orchestrator.agent_registry import discover_agents
from orchestrator.graph import build_graph

app = FastAPI(title="Orchestrator")
compiled_graph = None


class ChatRequest(BaseModel):
    message: str


@app.on_event("startup")
async def startup():
    global compiled_graph
    await discover_agents()
    compiled_graph = build_graph()


@app.get("/health")
def health():
    return {"status": "orchestrator is alive"}


@app.post("/chat")
async def chat(request: ChatRequest, authorization: str = Depends(get_current_user), token: str = ""):
    user = authorization
    customer_id = user.get("customer_id")

    config = {"configurable": {"thread_id": customer_id}}
    result = await compiled_graph.ainvoke(
        {
            "customer_id": customer_id,
            "token": token,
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
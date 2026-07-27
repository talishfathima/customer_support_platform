import os
import asyncio
import uvicorn
from fastapi import FastAPI

from agent_registry_service.models import AgentRegistration
from agent_registry_service.registry import (
    registerAgent,
    deregisterAgent,
    getAllAgents,
    getAgent,
    heartbeatAgent,
)

app = FastAPI(title="Agent Registry Service")


@app.on_event("startup")
async def start_prune_loop():
    async def prune_loop():
        while True:
            from agent_registry_service.registry import pruneStaleAgents
            pruneStaleAgents()
            await asyncio.sleep(30)
    asyncio.create_task(prune_loop())


@app.get("/health")
def health():
    return {"status": "registry service is alive"}


@app.post("/register")
def register(registration: AgentRegistration):
    agent = registerAgent(registration)
    return {"status": "registered", "agent": agent.dict()}


@app.delete("/agents/{name}")
def deregister(name: str):
    removed = deregisterAgent(name)
    if not removed:
        return {"status": "not_found"}
    return {"status": "removed", "name": name}


@app.get("/agents")
def list_agents():
    agents = getAllAgents()
    return {"agents": {k: v.dict() for k, v in agents.items()}}


@app.get("/agents/{name}")
def get_agent(name: str):
    agent = getAgent(name)
    if not agent:
        return {"error": "not_found"}
    return agent.dict()


@app.post("/heartbeat/{name}")
def heartbeat(name: str):
    updated = heartbeatAgent(name)
    if not updated:
        return {"status": "not_found"}
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "agent_registry_service.main:app",
        host="0.0.0.0",
        port=int(os.getenv("REGISTRY_PORT", 8200)),
        reload=True,
    )

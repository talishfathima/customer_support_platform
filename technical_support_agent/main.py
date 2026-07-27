import os
import asyncio
import httpx
import uvicorn
from fastapi import FastAPI

from a2a.server.routes import (
    add_a2a_routes_to_fastapi,
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from technical_support_agent.agentcard import AGENT_CARD
from technical_support_agent.executor import TechnicalSupportExecutor
from shared.logging_config import get_agent_logger

app = FastAPI(title="Technical Support Agent - A2A")
logger = get_agent_logger("technical-support-agent")

REGISTRY_URL = os.getenv("AGENT_REGISTRY_URL", "http://localhost:8200")
AGENT_URL = os.getenv("TECH_SUPPORT_AGENT_URL", "http://localhost:8103")
HEARTBEAT_INTERVAL = 30

request_handler = DefaultRequestHandler(
    agent_executor=TechnicalSupportExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=AGENT_CARD,
)

add_a2a_routes_to_fastapi(
    app,
    agent_card_routes=create_agent_card_routes(AGENT_CARD),
    jsonrpc_routes=create_jsonrpc_routes(request_handler, rpc_url="/"),
)


async def register_with_registry():
    payload = {
        "name": AGENT_CARD.name,
        "url": AGENT_URL,
        "description": AGENT_CARD.description,
        "skills": [{"id": s.id, "description": s.description} for s in AGENT_CARD.skills],
    }
    for attempt in range(1, 4):
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(f"{REGISTRY_URL}/register", json=payload, timeout=5)
                resp.raise_for_status()
                logger.info("Registered with agent registry")
                return
        except Exception as e:
            logger.warning(f"[Attempt {attempt}/3] Could not register with registry: {e}")
            if attempt < 3:
                await asyncio.sleep(2)
    logger.error("Failed to register with agent registry after 3 attempts")


async def heartbeat_loop():
    while True:
        await asyncio.sleep(HEARTBEAT_INTERVAL)
        try:
            async with httpx.AsyncClient() as client:
                await client.post(f"{REGISTRY_URL}/heartbeat/{AGENT_CARD.name}", timeout=5)
        except Exception:
            pass


@app.on_event("startup")
async def startup():
    logger.info("Technical support agent is now active")
    await register_with_registry()
    asyncio.create_task(heartbeat_loop())


@app.on_event("shutdown")
async def shutdown():
    try:
        async with httpx.AsyncClient() as client:
            await client.delete(f"{REGISTRY_URL}/agents/{AGENT_CARD.name}", timeout=5)
    except Exception:
        pass


@app.get("/health")
def health():
    logger.info("Technical support health check received")
    return {"status": "technical support agent (A2A) is alive"}


if __name__ == "__main__":
    logger.info("Starting Technical Support agent server on port %s", os.getenv("TECH_SUPPORT_PORT", "8103"))
    uvicorn.run(
        "technical_support_agent.main:app",
        host="0.0.0.0",
        port=int(os.getenv("TECH_SUPPORT_PORT", 8103)),
        reload=True,
    )
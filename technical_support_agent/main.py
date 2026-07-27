import os
import asyncio
import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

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
from shared.agent_registry import db as registry_db

app = FastAPI(title="Technical Support Agent - A2A")
logger = get_agent_logger("technical-support-agent")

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


def register_with_db():
    skills = [{"id": s.id, "description": s.description} for s in AGENT_CARD.skills]
    for attempt in range(1, 4):
        try:
            registry_db.register_agent(
                name=AGENT_CARD.name,
                url=AGENT_URL,
                description=AGENT_CARD.description,
                skills=skills,
            )
            logger.info("Registered with agent registry (database)")
            return
        except Exception as e:
            logger.warning(f"[Attempt {attempt}/3] Could not register: {e}")
            if attempt < 3:
                import time
                time.sleep(2)
    logger.error("Failed to register with agent registry after 3 attempts")


async def heartbeat_loop():
    while True:
        await asyncio.sleep(HEARTBEAT_INTERVAL)
        try:
            registry_db.heartbeat_agent(AGENT_CARD.name)
        except Exception:
            pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Technical support agent is now active")
    register_with_db()
    asyncio.create_task(heartbeat_loop())
    yield
    try:
        registry_db.deregister_agent(AGENT_CARD.name)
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

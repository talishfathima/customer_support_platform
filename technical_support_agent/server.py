import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager

from a2a.server.routes import (
    add_a2a_routes_to_fastapi,
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from technical_support_agent.agentcard import get_agent_card
from technical_support_agent.executor import TechnicalSupportExecutor
from technical_support_agent.config import settings
from shared.logging_config import get_agent_logger
from shared.agent_registry import db as registry_db

logger = get_agent_logger("technical-support-agent")


def create_app() -> FastAPI:
    agent_card = get_agent_card()

    request_handler = DefaultRequestHandler(
        agent_executor=TechnicalSupportExecutor(),
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )

    app = FastAPI(title=f"{settings.AGENT_NAME} - A2A")

    add_a2a_routes_to_fastapi(
        app,
        agent_card_routes=create_agent_card_routes(agent_card),
        jsonrpc_routes=create_jsonrpc_routes(request_handler, rpc_url="/"),
    )

    def register_with_db():
        skills = [{"id": s.id, "description": s.description} for s in agent_card.skills]
        for attempt in range(1, 4):
            try:
                registry_db.register_agent(
                    name=agent_card.name,
                    url=agent_card.supported_interfaces[0].url.rstrip("/"),
                    description=agent_card.description,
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
            await asyncio.sleep(settings.HEARTBEAT_INTERVAL)
            try:
                registry_db.heartbeat_agent(agent_card.name)
            except Exception:
                pass

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("%s is now active", settings.AGENT_NAME)
        register_with_db()
        asyncio.create_task(heartbeat_loop())
        yield
        try:
            registry_db.deregister_agent(agent_card.name)
        except Exception:
            pass

    app.router.lifespan_context = lifespan

    @app.get("/health")
    def health():
        return {"status": f"{settings.AGENT_NAME.lower()} (A2A) is alive"}

    return app

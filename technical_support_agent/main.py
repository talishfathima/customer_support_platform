import os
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

@app.on_event("startup")
def log_startup():
    logger.info("Technical support agent is now active")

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
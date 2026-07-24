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

from billing_agent.agentcard import AGENT_CARD
from billing_agent.executor import BillingExecutor
from shared.logging_config import get_agent_logger

app = FastAPI(title="Billing Agent - A2A")
logger = get_agent_logger("billing-agent")

request_handler = DefaultRequestHandler(
    agent_executor=BillingExecutor(),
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
    logger.info("Billing agent is now active")

@app.get("/health")
def health():
    logger.info("Billing health check received")
    return {"status": "billing agent (A2A) is alive"}

if __name__ == "__main__":
    logger.info("Starting Billing agent server on port %s", os.getenv("BILLING_AGENT_PORT", "8104"))
    uvicorn.run(
        "billing_agent.main:app",
        host="0.0.0.0",
        port=int(os.getenv("BILLING_AGENT_PORT", 8104)),
        reload=True,
    )
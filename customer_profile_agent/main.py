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

from customer_profile_agent.agent_card import AGENT_CARD
from customer_profile_agent.executor import CustomerProfileExecutor
from shared.logging_config import get_agent_logger

app = FastAPI(title="Customer Profile Agent - A2A")
logger = get_agent_logger("customer-profile-agent")

request_handler = DefaultRequestHandler(
    agent_executor=CustomerProfileExecutor(),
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
    logger.info("Customer profile agent is now active")

@app.get("/health")
def health():
    logger.info("Customer profile health check received")
    return {"status": "customer profile agent (A2A) is alive"}

if __name__ == "__main__":
    logger.info("Starting Customer Profile agent server on port %s", os.getenv("PROFILE_AGENT_PORT", "8101"))
    uvicorn.run(
        "customer_profile_agent.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PROFILE_AGENT_PORT", 8101)),
        reload=True,
    )
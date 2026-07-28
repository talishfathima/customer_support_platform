from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentProvider,
    AgentSkill,
)
from billing_agent.config import settings


def get_agent_card() -> AgentCard:
    return AgentCard(
        name=settings.AGENT_NAME,
        description=settings.AGENT_DESCRIPTION,
        version=settings.AGENT_VERSION,
        provider=AgentProvider(
            organization="Customer Support Platform",
            url="http://localhost",
        ),
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(
            streaming=False,
            push_notifications=False,
        ),
        supported_interfaces=[
            AgentInterface(
                url=f"{settings.AGENT_URL_BASE}/",
                protocol_binding="JSONRPC",
                protocol_version="1.0",
            ),
        ],
        skills=[
            AgentSkill(
                id="request_refund",
                name="Request Refund",
                description='Processes a refund request. Input should be a JSON string like {"record_id": "<uuid>", "amount": 49.99, "reason": "..."}.',
                tags=["billing", "refunds"],
                examples=['{"record_id": "a1b2c3d4-...", "amount": 49.99, "reason": "duplicate charge"}'],
                input_modes=["text"],
                output_modes=["text"],
            ),
        ],
    )

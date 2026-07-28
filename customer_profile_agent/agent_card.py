from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentProvider,
    AgentSkill,
)
from customer_profile_agent.config import settings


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
                id="get_customer_profile",
                name="Get Customer Profile",
                description='Fetches a customer\'s profile including name, email, phone, tier, and preferred language. Input should be a JSON string like {"customer_id": "<uuid>"}.',
                tags=["customer-profile", "identity"],
                examples=['{"customer_id": "fa83cbbb-dbc8-45a7-ab3e-65e9c4ed353c"}'],
                input_modes=["text"],
                output_modes=["text"],
            ),
        ],
    )

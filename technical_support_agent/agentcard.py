from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentProvider,
    AgentSkill,
)
from technical_support_agent.config import settings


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
                id="diagnose_technical_issue",
                name="Diagnose Technical Issue",
                description="Diagnoses technical support questions using a RAG-grounded knowledge base covering password resets, connectivity, error codes, device pairing, and account setup.",
                tags=["technical-support", "rag", "troubleshooting"],
                examples=["how do I reset my password", "my device won't connect"],
                input_modes=["text"],
                output_modes=["text"],
            ),
        ],
    )

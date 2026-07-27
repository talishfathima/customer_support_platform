import os
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, AgentInterface

skill = AgentSkill(
    id="request_refund",
    name="Request Refund",
    description='Processes a refund request. Input should be a JSON string like {"record_id": "<uuid>", "amount": 49.99, "reason": "..."}.',
    tags=["billing", "refunds"],
    examples=['{"record_id": "a1b2c3d4-...", "amount": 49.99, "reason": "duplicate charge"}'],
)

AGENT_CARD = AgentCard(
    name="Billing Agent",
    description="Handles billing records and refund requests, consulting Customer Profile Agent for tier information.",
    version="1.0.0",
    default_input_modes=["text"],
    default_output_modes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[skill],
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            protocol_version="1.0",
            url=os.getenv("BILLING_AGENT_URL", "http://localhost:8104") + "/",
        )
    ],
)
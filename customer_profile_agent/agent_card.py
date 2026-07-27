import os
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, AgentInterface

skill = AgentSkill(
    id="get_customer_profile",
    name="Get Customer Profile",
    description="Fetches a customer's profile including name, email, phone, tier, and preferred language. Input should be a JSON string like {\"customer_id\": \"<uuid>\"}.",
    tags=["customer-profile", "identity"],
    examples=['{"customer_id": "fa83cbbb-dbc8-45a7-ab3e-65e9c4ed353c"}'],
)

AGENT_CARD = AgentCard(
    name="Customer Profile Agent",
    description="Provides customer identity and profile data to other agents.",
    version="1.0.0",
    default_input_modes=["text"],
    default_output_modes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[skill],
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            protocol_version="1.0",
            url=os.getenv("PROFILE_AGENT_URL", "http://localhost:8101") + "/",
        )
    ],
)
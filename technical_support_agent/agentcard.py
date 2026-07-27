import os
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, AgentInterface

skill = AgentSkill(
    id="diagnose_technical_issue",
    name="Diagnose Technical Issue",
    description="Diagnoses technical support questions using a RAG-grounded knowledge base covering password resets, connectivity, error codes, device pairing, and account setup.",
    tags=["technical-support", "rag", "troubleshooting"],
    examples=["how do I reset my password", "my device won't connect"],
)

AGENT_CARD = AgentCard(
    name="Technical Support Agent",
    description="Handles technical support diagnosis using RAG over enterprise troubleshooting documentation.",
    version="1.0.0",
    default_input_modes=["text"],
    default_output_modes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[skill],
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            protocol_version="1.0",
            url=os.getenv("TECH_SUPPORT_AGENT_URL", "http://localhost:8103") + "/",
        )
    ],
)
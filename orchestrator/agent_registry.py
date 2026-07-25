import httpx

KNOWN_AGENT_URLS = [
    "http://localhost:8101",  # Customer Profile Agent
    "http://localhost:8103",  # Technical Support Agent
    "http://localhost:8104",  # Billing Agent
]

AGENT_REGISTRY = {}


async def discover_agents():
    """Fetches each agent's real Agent Card and builds the registry.
    Add a new agent by just adding its URL above — no other code changes."""
    async with httpx.AsyncClient() as client:
        for url in KNOWN_AGENT_URLS:
            try:
                response = await client.get(f"{url}/.well-known/agent-card.json", timeout=5)
                response.raise_for_status()
                card = response.json()
                AGENT_REGISTRY[card["name"]] = {
                    "url": url,
                    "description": card.get("description", ""),
                    "skills": card.get("skills", []),
                }
            except Exception as e:
                print(f"Could not discover agent at {url}: {e}")
    return AGENT_REGISTRY


def get_registry_summary() -> str:
    """Builds a plain-text summary of available agents and their skills,
    fed to the LLM so it can pick the right one(s) dynamically."""
    lines = []
    for name, info in AGENT_REGISTRY.items():
        skill_desc = "; ".join(s.get("description", "") for s in info["skills"])
        lines.append(f"- {name}: {info['description']} (Skills: {skill_desc})")
    return "\n".join(lines)
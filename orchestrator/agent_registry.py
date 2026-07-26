import httpx
import asyncio

KNOWN_AGENT_URLS = [
    "http://localhost:8101",
    "http://localhost:8103",
    "http://localhost:8104",
]

AGENT_REGISTRY = {}


async def discover_agents(retries: int = 3, delay: float = 2.0):
    """Fetches each agent's real Agent Card and builds the registry.
    Retries a few times in case an agent is still starting up."""
    async with httpx.AsyncClient() as client:
        for url in KNOWN_AGENT_URLS:
            for attempt in range(1, retries + 1):
                try:
                    response = await client.get(f"{url}/.well-known/agent-card.json", timeout=5)
                    response.raise_for_status()
                    card = response.json()
                    AGENT_REGISTRY[card["name"]] = {
                        "url": url,
                        "description": card.get("description", ""),
                        "skills": card.get("skills", []),
                    }
                    break  # success, stop retrying this URL
                except Exception as e:
                    print(f"[Attempt {attempt}/{retries}] Could not discover agent at {url}: {e}")
                    if attempt < retries:
                        await asyncio.sleep(delay)
    return AGENT_REGISTRY

def get_registry_summary() -> str:
    """Builds a plain-text summary of available agents and their skills,
    fed to the LLM so it can pick the right one(s) dynamically."""
    lines = []
    for name, info in AGENT_REGISTRY.items():
        skill_desc = "; ".join(s.get("description", "") for s in info["skills"])
        lines.append(f"- {name}: {info['description']} (Skills: {skill_desc})")
    return "\n".join(lines)
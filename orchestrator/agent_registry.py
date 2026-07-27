import os
import httpx
import asyncio

REGISTRY_URL = os.getenv("AGENT_REGISTRY_URL", "http://localhost:8200")

AGENT_REGISTRY = {}


async def discover_agents(retries: int = 3, delay: float = 2.0):
    """Fetches all registered agents from the registry service and builds the local cache."""
    for attempt in range(1, retries + 1):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{REGISTRY_URL}/agents", timeout=5)
                response.raise_for_status()
                data = response.json()
                agents = data.get("agents", {})
                AGENT_REGISTRY.clear()
                for name, info in agents.items():
                    AGENT_REGISTRY[name] = {
                        "url": info["url"],
                        "description": info.get("description", ""),
                        "skills": info.get("skills", []),
                    }
                return AGENT_REGISTRY
        except Exception as e:
            print(f"[Attempt {attempt}/{retries}] Could not reach registry at {REGISTRY_URL}: {e}")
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

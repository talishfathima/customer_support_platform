from shared.agent_registry.db import get_active_agents, prune_stale_agents

AGENT_REGISTRY = {}


def discover_agents():
    """Fetches all active agents from the database and builds the local cache."""
    try:
        agents = get_active_agents()
        AGENT_REGISTRY.clear()
        AGENT_REGISTRY.update(agents)
    except Exception as e:
        print(f"[ERROR] Could not discover agents from database: {e}")
    return AGENT_REGISTRY


def get_registry_summary() -> str:
    """Builds a plain-text summary of available agents and their skills,
    fed to the LLM so it can pick the right one(s) dynamically."""
    lines = []
    for name, info in AGENT_REGISTRY.items():
        skill_desc = "; ".join(s.get("description", "") for s in info["skills"])
        lines.append(f"- {name}: {info['description']} (Skills: {skill_desc})")
    return "\n".join(lines)

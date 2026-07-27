import time
from typing import Dict, Optional
from datetime import datetime, timedelta

from agent_registry_service.models import AgentInfo, AgentRegistration


HEARTBEAT_TIMEOUT_SECONDS = 60
REGISTRY: Dict[str, AgentInfo] = {}


def registerAgent(registration: AgentRegistration) -> AgentInfo:
    now = datetime.utcnow()
    agent = AgentInfo(
        name=registration.name,
        url=registration.url,
        description=registration.description,
        skills=registration.skills,
        registered_at=now,
        last_heartbeat=now,
    )
    REGISTRY[registration.name] = agent
    return agent


def deregisterAgent(name: str) -> bool:
    if name in REGISTRY:
        del REGISTRY[name]
        return True
    return False


def getAllAgents() -> Dict[str, AgentInfo]:
    pruneStaleAgents()
    return dict(REGISTRY)


def getAgent(name: str) -> Optional[AgentInfo]:
    pruneStaleAgents()
    return REGISTRY.get(name)


def heartbeatAgent(name: str) -> bool:
    if name in REGISTRY:
        REGISTRY[name].last_heartbeat = datetime.utcnow()
        return True
    return False


def pruneStaleAgents():
    now = datetime.utcnow()
    stale = [
        name
        for name, agent in REGISTRY.items()
        if (now - agent.last_heartbeat).total_seconds() > HEARTBEAT_TIMEOUT_SECONDS
    ]
    for name in stale:
        del REGISTRY[name]

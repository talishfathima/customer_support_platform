from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class AgentSkillInfo(BaseModel):
    id: str
    description: str = ""


class AgentRegistration(BaseModel):
    name: str
    url: str
    description: str = ""
    skills: List[AgentSkillInfo] = []


class AgentInfo(BaseModel):
    name: str
    url: str
    description: str
    skills: List[AgentSkillInfo]
    registered_at: datetime
    last_heartbeat: datetime

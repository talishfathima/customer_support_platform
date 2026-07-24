from pydantic import BaseModel
from typing import Optional

class CustomerProfile(BaseModel):
    customer_id: str
    name: str
    email: str
    phone: Optional[str] = None
    tier: str
    preferred_language: str

class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = None
from pydantic import BaseModel

class RefundRequest(BaseModel):
    record_id: str
    amount: float
    reason: str

class RefundResponse(BaseModel):
    refund_id: str
    status: str
    message: str



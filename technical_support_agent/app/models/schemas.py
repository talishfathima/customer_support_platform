from pydantic import BaseModel

class DiagnoseRequest(BaseModel):
    question: str

class DiagnoseResponse(BaseModel):
    answer: str
    sources: list[str]
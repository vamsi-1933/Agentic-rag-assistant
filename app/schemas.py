from pydantic import BaseModel
from typing import Optional


class AskRequest(BaseModel):
    question: str


class TraceEvent(BaseModel):
    step: str
    latency_ms: Optional[float] = None


class AskResponse(BaseModel):
    trace_id: str
    answer: str
    citations: list[str]
    verified: bool
    latency_ms: float
    trace: list[dict]
from pydantic import BaseModel
from typing import List, Optional

class Entity(BaseModel):
    type: str
    value: str
    isSuspicious: bool

class SimilarComplaint(BaseModel):
    id: str
    title: str
    score: float

class ComplaintCreate(BaseModel):
    title: str
    description: str
    financial_loss: Optional[float] = None

class ComplaintResponse(BaseModel):
    id: str
    title: str
    category: str
    confidence: float
    riskScore: int
    riskExplanation: str
    loss: Optional[str] = None
    date: str
    status: str
    description: str
    entities: List[Entity] = []
    similar: List[SimilarComplaint] = []

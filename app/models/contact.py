from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Имя")
    phone: str = Field(..., min_length=10, max_length=20, description="Телефон")
    email: EmailStr = Field(..., description="Email")
    comment: str = Field(..., min_length=10, max_length=1000, description="Комментарий")


class AIAnalysis(BaseModel):
    sentiment: str = Field(..., description="positive / neutral / negative")
    category: str = Field(..., description="Тип обращения")
    auto_reply: str = Field(..., description="AI-ответ")
    confidence: float = Field(..., ge=0, le=1)


class ContactResponse(BaseModel):
    success: bool
    message: str
    id: Optional[str] = None
    analysis: Optional[AIAnalysis] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str


class MetricsResponse(BaseModel):
    total_requests: int
    requests_today: int
    sentiment_breakdown: Dict[str, int]
    category_breakdown: Dict[str, int]


class ErrorResponse(BaseModel):
    detail: str
    status_code: int

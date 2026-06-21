from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Имя")
    phone: str = Field(..., min_length=10, max_length=20, description="Телефон")
    email: EmailStr = Field(..., description="Email")
    comment: str = Field(..., min_length=10, max_length=1000, description="Комментарий")


class ContactResponse(BaseModel):
    success: bool
    message: str
    id: Optional[str] = None
    ai_reply: Optional[str] = Field(None, description="AI-ответ на обращение")


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str


class MetricsResponse(BaseModel):
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time: float
    ai_analyses_count: int


class ErrorResponse(BaseModel):
    detail: str
    status_code: int

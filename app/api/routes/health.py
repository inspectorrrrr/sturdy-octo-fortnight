from fastapi import APIRouter
from datetime import datetime
from ...models.contact import HealthResponse, MetricsResponse
from ...config import settings
from ...services.contact_service import contact_service

router = APIRouter(prefix="/api", tags=["Система"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Проверка статуса",
    description="Проверка работоспособности API.",
)
async def health_check():
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        timestamp=datetime.utcnow().isoformat(),
    )


@router.get(
    "/metrics",
    response_model=MetricsResponse,
    summary="Метрики сервиса",
    description="Статистика запросов и производительности.",
)
async def get_metrics():
    metrics = contact_service.get_metrics()
    return MetricsResponse(**metrics)

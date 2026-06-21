from fastapi import APIRouter, Request
from ...models.contact import ContactRequest, ContactResponse, ErrorResponse, MetricsResponse
from ...services.contact_service import contact_service
from ...utils.rate_limiter import rate_limiter
from ...exceptions import RateLimitError

router = APIRouter(prefix="/api", tags=["Обращения"])


@router.post(
    "/contact",
    response_model=ContactResponse,
    responses={
        429: {"model": ErrorResponse, "description": "Превышен лимит запросов"},
        422: {"model": ErrorResponse, "description": "Ошибка валидации"},
        500: {"model": ErrorResponse, "description": "Внутренняя ошибка сервера"},
    },
    summary="Отправить форму обратной связи",
    description="Отправка формы с именем, телефоном, email и комментарием. Включает AI-анализ тональности.",
)
async def submit_contact(contact: ContactRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"

    if not rate_limiter.is_allowed(client_ip):
        raise RateLimitError()

    return await contact_service.process_contact(contact, client_ip)

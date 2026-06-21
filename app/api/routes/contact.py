from fastapi import APIRouter, Request, HTTPException
from ...models.contact import ContactRequest, ContactResponse, ErrorResponse
from ...services.contact_service import contact_service
from ...utils.rate_limiter import rate_limiter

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
        raise HTTPException(
            status_code=429,
            detail="Превышен лимит запросов. Пожалуйста, попробуйте позже.",
        )

    result = await contact_service.process_contact(contact, client_ip)

    if not result.success:
        raise HTTPException(status_code=500, detail=result.message)

    return result

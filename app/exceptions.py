from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .utils.logger import request_logger


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class RateLimitError(AppError):
    def __init__(self):
        super().__init__("Превышен лимит запросов. Попробуйте позже.", status_code=429)


class EmailError(AppError):
    def __init__(self, detail: str = "Не удалось отправить email"):
        super().__init__(detail, status_code=502)


class AIError(AppError):
    def __init__(self, detail: str = "AI-сервис недоступен"):
        super().__init__(detail, status_code=503)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError):
        request_logger.log_error(f"AppError: {exc.message} (status {exc.status_code})")
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "status_code": exc.status_code},
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(_request: Request, exc: Exception):
        request_logger.log_error(f"Unhandled exception: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Внутренняя ошибка сервера", "status_code": 500},
        )

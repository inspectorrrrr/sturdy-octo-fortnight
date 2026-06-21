import time
from typing import Dict

from ..models.contact import ContactRequest, ContactResponse
from ..repositories.contact_repository import contact_repository
from ..services.email_service import email_service
from ..services.ai_service import ai_service
from ..utils.logger import request_logger


class ContactService:
    def __init__(self):
        self.request_count = 0
        self.success_count = 0
        self.error_count = 0
        self.total_response_time = 0.0
        self.ai_analyses_count = 0

    async def process_contact(self, contact: ContactRequest, client_ip: str) -> ContactResponse:
        start_time = time.time()
        self.request_count += 1

        try:
            ai_analysis = await ai_service.analyze_sentiment(contact.comment)
            ai_reply = await ai_service.generate_reply(contact.name, contact.comment)
            self.ai_analyses_count += 1

            contact_id = contact_repository.save_contact(contact, ai_analysis)

            await email_service.send_owner_notification(
                contact.name, contact.email, contact.comment
            )
            await email_service.send_user_confirmation(
                contact.name, contact.email
            )

            response_time = time.time() - start_time
            self.total_response_time += response_time
            self.success_count += 1

            request_logger.log_request(
                method="POST",
                path="/api/contact",
                status_code=200,
                client_ip=client_ip,
                response_time=response_time,
            )

            return ContactResponse(
                success=True,
                message="Форма обратной связи успешно отправлена",
                id=contact_id,
                ai_reply=ai_reply,
            )

        except Exception as e:
            response_time = time.time() - start_time
            self.total_response_time += response_time
            self.error_count += 1

            request_logger.log_request(
                method="POST",
                path="/api/contact",
                status_code=500,
                client_ip=client_ip,
                response_time=response_time,
                error=str(e),
            )
            request_logger.log_error(str(e))

            return ContactResponse(
                success=False,
                message="Не удалось обработать форму обратной связи",
            )

    def get_metrics(self) -> Dict:
        return {
            "total_requests": self.request_count,
            "successful_requests": self.success_count,
            "failed_requests": self.error_count,
            "average_response_time": round(
                self.total_response_time / max(1, self.request_count), 3
            ),
            "ai_analyses_count": self.ai_analyses_count,
        }


contact_service = ContactService()

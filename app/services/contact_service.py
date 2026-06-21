import time
import asyncio
from typing import Dict

from ..models.contact import ContactRequest, ContactResponse
from ..repositories.contact_repository import contact_repository
from ..services.email_service import email_service
from ..services.ai_service import ai_service
from ..utils.logger import request_logger
from ..exceptions import EmailError


class ContactService:
    async def process_contact(self, contact: ContactRequest, client_ip: str) -> ContactResponse:
        start_time = time.time()

        try:
            analysis = await ai_service.analyze(contact.comment, contact.name)

            contact_id = contact_repository.save_contact(contact, analysis)

            analysis_summary = (
                f"Тональность: {analysis.sentiment} | "
                f"Категория: {analysis.category} | "
                f"Уверенность: {analysis.confidence}"
            )
            asyncio.create_task(
                email_service.send_owner_notification(
                    contact.name, contact.email, contact.comment, analysis_summary
                )
            )
            asyncio.create_task(
                email_service.send_user_confirmation(contact.name, contact.email)
            )

            response_time = time.time() - start_time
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
                analysis=analysis,
            )

        except Exception as e:
            response_time = time.time() - start_time
            request_logger.log_request(
                method="POST",
                path="/api/contact",
                status_code=500,
                client_ip=client_ip,
                response_time=response_time,
                error=str(e),
            )
            request_logger.log_error(str(e))
            raise

    def get_metrics(self) -> Dict:
        return contact_repository.get_metrics()


contact_service = ContactService()

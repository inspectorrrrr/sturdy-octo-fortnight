import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from ..config import settings
from ..utils.logger import request_logger


class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM
        self.email_to = settings.EMAIL_TO
        self.enabled = bool(self.smtp_user and self.smtp_password)

    async def send_owner_notification(self, name: str, email: str, comment: str, analysis_summary: str = "") -> bool:
        if not self.enabled:
            request_logger.log_error("Почтовый сервис не настроен")
            return False

        subject = f"Новая заявка с формы обратной связи от {name}"
        body = f"""
Новая заявка с формы обратной связи:

Имя: {name}
Email: {email}
Комментарий: {comment}

---
AI-анализ:
{analysis_summary}

Автоматическое уведомление с лендинга разработчика.
"""
        return await self._send_email(self.email_to, subject, body)

    async def send_user_confirmation(self, name: str, user_email: str) -> bool:
        if not self.enabled:
            return False

        subject = "Спасибо за обращение!"
        body = f"""
Уважаемый(ая) {name},

Благодарим за обращение! Мы получили ваше сообщение и ответим в ближайшее время.

С уважением,
Команда разработчика
"""
        return await self._send_email(user_email, subject, body)

    async def _send_email(self, to: str, subject: str, body: str) -> bool:
        try:
            message = MIMEMultipart()
            message["From"] = self.email_from
            message["To"] = to
            message["Subject"] = subject
            message.attach(MIMEText(body, "plain", "utf-8"))

            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=False,
                start_tls=True,
            )
            return True

        except Exception as e:
            request_logger.log_error(f"Не удалось отправить email: {str(e)}")
            return False


email_service = EmailService()

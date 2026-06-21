import httpx
import json
from ..config import settings
from ..models.contact import AIAnalysis
from ..exceptions import AIError
from ..utils.logger import request_logger


SYSTEM_PROMPT = """Ты - ассистент, который анализирует обращения с формы обратной связи.
Верни JSON объект с полями:
- sentiment: "positive" | "neutral" | "negative"
- category: "project_request" | "collaboration" | "question" | "complaint" | "other"
- auto_reply: профессиональный ответ на русском (2-3 предложения)
- confidence: число от 0 до 1

Верни ТОЛЬКО JSON, без markdown."""

CATEGORIES = {
    "project_request": ["проект", "заказ", "разработка", "создать", "нужен сайт", "приложение", "нужен"],
    "collaboration": ["сотрудничество", "партнерство", "совместный", "вместе", "партнер"],
    "question": ["вопрос", "подскажите", "как", "где", "когда", "можно ли", "?"],
    "complaint": ["жалоба", "проблема", "не работает", "ошибка", "баг", "ужасно"],
}

SENTIMENT_POSITIVE = [
    "хорошо", "отлично", "превосходно", "замечательно", "супер",
    "класс", "круто", "спасибо", "благодарю", "нравится",
    "люблю", "восхитительно", "прекрасно", "великолепно",
    "good", "great", "excellent", "amazing", "wonderful", "thank", "love",
]

SENTIMENT_NEGATIVE = [
    "плохо", "ужасно", "отвратительно", "кошмар", "хуже",
    "ненавижу", "разочарование", "проблема", "ошибка", "баг",
    "не работает", "глючит", "тормозит", "раздражает",
    "bad", "terrible", "awful", "hate", "poor", "disappointing",
]


class AIService:
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.use_api = bool(self.api_key)

    async def analyze(self, comment: str, contact_name: str = "") -> AIAnalysis:
        if self.use_api:
            try:
                return await self._api_analyze(comment, contact_name)
            except Exception as e:
                request_logger.log_error(f"OpenAI failed, using fallback: {str(e)}")
        return self._local_analyze(comment, contact_name)

    async def _api_analyze(self, comment: str, contact_name: str) -> AIAnalysis:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "gpt-5.5",
                    "temperature": 0.3,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"Имя: {contact_name}\nСообщение: {comment}"},
                    ],
                },
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            return AIAnalysis(**data)

    def _local_analyze(self, comment: str, contact_name: str) -> AIAnalysis:
        lower = comment.lower()

        neg_count = sum(1 for w in SENTIMENT_NEGATIVE if w in lower)
        pos_count = sum(1 for w in SENTIMENT_POSITIVE if w in lower)
        if neg_count > pos_count:
            sentiment = "negative"
            confidence = min(0.9, 0.6 + (neg_count - pos_count) * 0.1)
        elif pos_count > neg_count:
            sentiment = "positive"
            confidence = min(0.9, 0.6 + (pos_count - neg_count) * 0.1)
        else:
            sentiment = "neutral"
            confidence = 0.5

        category = "other"
        for cat, keywords in CATEGORIES.items():
            if any(w in lower for w in keywords):
                category = cat
                break

        replies = {
            "project_request": "Спасибо за обращение! Мы рассмотрим ваш запрос и свяжемся с вами для обсуждения деталей проекта.",
            "collaboration": "Благодарим за интерес к сотрудничеству! Мы изучим ваше предложение и ответим в течение 24 часов.",
            "question": "Спасибо за ваш вопрос! Мы подготовим подробный ответ и свяжемся с вами.",
            "complaint": "Приносим извинения за неудобства. Мы обязательно разберёмся и свяжемся с вами.",
            "other": "Спасибо за ваше сообщение! Мы рассмотрим его и ответим в ближайшее время.",
        }

        greeting = f"Уважаемый(ая) {contact_name}," if contact_name else ""
        body = replies.get(category, replies["other"])
        if sentiment == "negative":
            body += " Ценим вашу обратную связь и работаем над улучшением."
        auto_reply = f"{greeting}\n\n{body}\n\nС уважением,\nКоманда разработчика" if greeting else body

        return AIAnalysis(
            sentiment=sentiment,
            category=category,
            auto_reply=auto_reply,
            confidence=round(confidence, 2),
        )


ai_service = AIService()

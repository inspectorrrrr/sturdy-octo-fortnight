import httpx
import json
from typing import Dict, Optional
from ..config import settings


class AIService:
    """AI-сервис с поддержкой OpenAI API и локальным fallback."""

    POSITIVE_WORDS = [
        "хорошо", "отлично", "превосходно", "замечательно", "супер",
        "класс", "круто", "спасибо", "благодарю", "нравится",
        "люблю", "восхитительно", "прекрасно", "великолепно",
        "good", "great", "excellent", "amazing", "wonderful", "thank", "love",
    ]

    NEGATIVE_WORDS = [
        "плохо", "ужасно", "отвратительно", "кошмар", "хуже",
        "ненавижу", "разочарование", "проблема", "ошибка", "баг",
        "не работает", "глючит", "тормозит", "раздражает",
        "bad", "terrible", "awful", "hate", "poor", "disappointing",
    ]

    TOPICS = {
        "сотрудничество": ["сотрудничество", "партнерство", "совместный", "вместе"],
        "вакансия": ["вакансия", "работа", "должность", "позиция", "нанять", "ищем"],
        "проект": ["проект", "заказ", "разработка", "создать", "нужен сайт", "приложение"],
        "вопрос": ["вопрос", "подскажите", "как", "где", "когда", "можно ли"],
        "жалоба": ["жалоба", "проблема", "не работает", "ошибка", "баг"],
    }

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.use_api = bool(self.api_key)

    async def analyze_sentiment(self, text: str) -> Dict:
        """Анализ тональности через OpenAI или локально."""
        if self.use_api:
            try:
                return await self._api_analyze_sentiment(text)
            except Exception:
                return self._local_analyze_sentiment(text)
        return self._local_analyze_sentiment(text)

    async def classify_topic(self, text: str) -> str:
        """Классификация темы через OpenAI или локально."""
        if self.use_api:
            try:
                return await self._api_classify_topic(text)
            except Exception:
                return self._local_classify_topic(text)
        return self._local_classify_topic(text)

    async def generate_reply(self, contact_name: str, comment: str) -> str:
        """Генерация ответа через OpenAI или локально."""
        if self.use_api:
            try:
                return await self._api_generate_reply(contact_name, comment)
            except Exception:
                return self._local_generate_reply(contact_name, comment)
        return self._local_generate_reply(contact_name, comment)

    # --- OpenAI API методы ---

    async def _api_analyze_sentiment(self, text: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "gpt-5.5",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Проанализируй тональность текста. Ответь JSON: {\"sentiment\": \"positive|negative|neutral\", \"confidence\": 0.0-1.0, \"summary\": \"краткое описание на русском\"}"
                        },
                        {"role": "user", "content": text}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 150,
                },
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            return json.loads(content)

    async def _api_classify_topic(self, text: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "gpt-5.5",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Классифицируй тему обращения. Варианты: сотрудничество, вакансия, проект, вопрос, жалоба, общий. Ответь только одним словом."
                        },
                        {"role": "user", "content": text}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 10,
                },
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            topic = result["choices"][0]["message"]["content"].strip().lower()
            return topic if topic in self.TOPICS or topic == "общий" else "общий"

    async def _api_generate_reply(self, contact_name: str, comment: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "gpt-5.5",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Сгенерируй профессиональный ответ на обращение с формы обратной связи. Отвечай на русском языке. Будь вежливым и конкретным."
                        },
                        {
                            "role": "user",
                            "content": f"Имя: {contact_name}\nСообщение: {comment}"
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 200,
                },
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]

    # --- Локальные методы (fallback) ---

    def _local_analyze_sentiment(self, text: str) -> Dict:
        text_lower = text.lower()
        pos_count = sum(1 for w in self.POSITIVE_WORDS if w in text_lower)
        neg_count = sum(1 for w in self.NEGATIVE_WORDS if w in text_lower)

        if pos_count > neg_count:
            sentiment = "positive"
            confidence = min(0.9, 0.6 + (pos_count - neg_count) * 0.1)
        elif neg_count > pos_count:
            sentiment = "negative"
            confidence = min(0.9, 0.6 + (neg_count - pos_count) * 0.1)
        else:
            sentiment = "neutral"
            confidence = 0.5

        topic = self._local_classify_topic(text)
        summaries = {
            "positive": f"Позитивное обращение по теме: {topic}",
            "negative": f"Негативное обращение по теме: {topic}, требуется внимание",
            "neutral": f"Нейтральное обращение по теме: {topic}",
        }

        return {
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "summary": summaries[sentiment],
            "source": "local",
        }

    def _local_classify_topic(self, text: str) -> str:
        text_lower = text.lower()
        scores = {}
        for topic, keywords in self.TOPICS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[topic] = score
        return max(scores, key=scores.get) if scores else "общий"

    def _local_generate_reply(self, contact_name: str, comment: str) -> str:
        sentiment = self._local_analyze_sentiment(comment)
        topic = self._local_classify_topic(comment)

        greeting = f"Уважаемый(ая) {contact_name},"

        replies = {
            "вакансия": "Благодарим за интерес к сотрудничеству! Мы рассмотрим ваше предложение и свяжемся с вами в ближайшее время.",
            "проект": "Спасибо за обращение! Мы изучим детали вашего проекта и подготовим ответ в течение 24 часов.",
            "сотрудничество": "Мы рады вашему интересу к сотрудничеству! Наш менеджер свяжется с вами для обсуждения деталей.",
            "жалоба": "Приносим извинения за неудобства. Мы обязательно разберёмся с вашей проблемой и свяжемся с вами.",
            "вопрос": "Спасибо за ваш вопрос! Мы подготовим подробный ответ и отправим его на указанную почту.",
            "общий": "Благодарим за обращение! Мы получили ваше сообщение и ответим в ближайшее время.",
        }

        body = replies.get(topic, replies["общий"])

        if sentiment["sentiment"] == "negative":
            body += " Ценим вашу обратную связь и работаем над улучшением."

        return f"{greeting}\n\n{body}\n\nС уважением,\nКоманда разработчика"


ai_service = AIService()

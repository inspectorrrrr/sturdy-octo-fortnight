# Developer Landing API

Backend API для лендинга разработчика с AI-анализом формы обратной связи.

## Стек технологий

- **Backend**: Python 3.11+, FastAPI
- **Frontend**: Vue 3 (CDN, без сборки)
- **AI**: OpenAI API (с локальным fallback)
- **Хранение**: Файловое (JSON)
- **Почта**: SMTP через aiosmtplib

## Быстрый старт

```bash
# 1. Клонировать и настроить
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Настроить окружение
cp .env.example .env
# Отредактировать .env:
#   - SMTP-данные для отправки почты
#   - OPENAI_API_KEY (опционально, без него работает локальный AI)

# 3. Запустить сервер
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/contact` | Отправить форму обратной связи с AI-анализом |
| GET | `/api/health` | Проверка статуса |
| GET | `/api/metrics` | Статистика запросов |
| GET | `/docs` | Swagger UI документация |
| GET | `/redoc` | ReDoc документация |

## Архитектура

```
app/
├── main.py              # FastAPI, middleware, роутеры, статика
├── config.py            # Настройки из .env
├── exceptions.py        # Кастомные ошибки, глобальный error handler
├── api/routes/          # Обработчики маршрутов
│   ├── contact.py       # POST /api/contact
│   └── health.py        # GET /api/health, /api/metrics
├── services/            # Бизнес-логика
│   ├── contact_service.py   # Оркестрация обработки
│   ├── email_service.py     # Отправка email (fire-and-forget)
│   └── ai_service.py        # OpenAI API + локальный fallback
├── repositories/        # Хранение данных
│   └── contact_repository.py
├── models/              # Pydantic схемы
│   └── contact.py
├── utils/               # Утилиты
│   ├── rate_limiter.py  # Rate limiting (файловый)
│   └── logger.py        # Логирование (RotatingFileHandler)
└── static/              # Фронтенд (Vue 3 SPA)
    └── index.html       # Лендинг с формой обратной связи
```

## Примеры API

### Отправка формы

```bash
curl -X POST http://localhost:8000/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Иван Иванов",
    "phone": "+79001234567",
    "email": "ivan@example.com",
    "comment": "Хочу обсудить сотрудничество по проекту"
  }'
```

Ответ:
```json
{
  "success": true,
  "message": "Форма обратной связи успешно отправлена",
  "id": "66224ef0-79e9-4817-a5ce-109da2faa6ce",
  "analysis": {
    "sentiment": "positive",
    "category": "project_request",
    "auto_reply": "Уважаемый(ая) Иван Иванов,\n\nСпасибо за обращение! Мы рассмотрим ваш запрос и свяжемся с вами для обсуждения деталей проекта.\n\nС уважением,\nКоманда разработчика",
    "confidence": 0.7
  }
}
```

### Проверка статуса

```bash
curl http://localhost:8000/api/health
```

### Метрики

```bash
curl http://localhost:8000/api/metrics
```

Ответ:
```json
{
  "total_requests": 4,
  "requests_today": 4,
  "sentiment_breakdown": {
    "neutral": 2,
    "positive": 1,
    "negative": 1
  },
  "category_breakdown": {
    "project_request": 3,
    "complaint": 1
  }
}
```

## Конфигурация

| Переменная | Описание | Значение по умолчанию |
|------------|----------|----------------------|
| `OPENAI_API_KEY` | Ключ OpenAI API | (пусто = локальный AI) |
| `SMTP_HOST` | SMTP сервер | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP порт | `587` |
| `SMTP_USER` | SMTP логин | (обязательно для почты) |
| `SMTP_PASSWORD` | SMTP пароль | (обязательно для почты) |
| `EMAIL_FROM` | Email отправителя | (обязательно для почты) |
| `EMAIL_TO` | Email получателя | (обязательно для почты) |
| `RATE_LIMIT_REQUESTS` | Максимум запросов | `10` |
| `RATE_LIMIT_WINDOW_SECONDS` | Окно лимита | `60` |
| `CORS_ORIGINS` | Разрешенные origins (JSON) | `["http://localhost:3000"]` |

## AI-интеграция

### Используемые инструменты

- **OpenAI API** - основной AI-провайдер
- **Локальный анализ** - fallback при отсутствии API-ключа

### Реализованные AI-функции

1. **Анализ тональности** - определяет тон обращения (позитивный/негативный/нейтральный)
2. **Классификация запросов** - определяет тип: вакансия, проект, сотрудничество, вопрос, жалоба
3. **Генерация ответа** - создает профессиональный ответ на обращение

### Fallback механизм

При отсутствии `OPENAI_API_KEY` или ошибке API:
- Анализ тональности: подсчет позитивных/негативных слов из словаря
- Классификация: поиск ключевых слов по темам
- Генерация ответа: шаблоны по типу обращения

### Промпты (OpenAI API)

```
Ты - ассистент, который анализирует обращения с формы обратной связи.
Верни JSON объект с полями:
- sentiment: "positive" | "neutral" | "negative"
- category: "project_request" | "collaboration" | "question" | "complaint" | "other"
- auto_reply: профессиональный ответ на русском (2-3 предложения)
- confidence: число от 0 до 1

Верни ТОЛЬКО JSON, без markdown.
```

Один вызов API возвращает полный анализ (тональность + категория + ответ + уверенность).

## Что сделано с помощью AI

Генерировались с помощью OpenCode (Claude):
- Структура проекта и архитектура
- Все Python-модули
- Pydantic-схемы
- FastAPI роуты и middleware
- AI-сервис с OpenAI интеграцией
- Rate limiter и логгер

Вручную дорабатывалось:
- Настройка CORS и middleware
- Форматирование ответов API
- Тексты email-шаблонов

## Хранение данных

- **Логи**: `data/logs/requests.log` - Все запросы (JSON, ротация 5 МБ)
- **Контакты**: `data/storage/contacts.json` - Заявки с AI-анализом
- **Метрики**: `data/storage/metrics.json` - Агрегированная статистика (sentiment/category breakdowns)
- **Rate Limit**: `data/storage/rate_limit.json` - Состояние лимитов (auto-created)

## Разработка

```bash
# Запуск с авто-перезагрузкой
uvicorn app.main:app --reload

# Проверка типов
mypy app/

# Линтинг
ruff check app/
```

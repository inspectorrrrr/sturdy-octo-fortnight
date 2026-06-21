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
├── api/routes/          # Обработчики маршрутов
│   ├── contact.py       # POST /api/contact
│   └── health.py        # GET /api/health, /api/metrics
├── services/            # Бизнес-логика
│   ├── contact_service.py   # Оркестрация обработки
│   ├── email_service.py     # Отправка email
│   └── ai_service.py        # OpenAI API + локальный fallback
├── repositories/        # Хранение данных
│   └── contact_repository.py
├── models/              # Pydantic схемы
│   └── contact.py
├── utils/               # Утилиты
│   ├── rate_limiter.py  # Rate limiting (файловый)
│   └── logger.py        # Логирование запросов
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
  "id": "uuid-here",
  "ai_reply": "Уважаемый(ая) Иван Иванов,\n\nМы рады вашему интересу к сотрудничеству!..."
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
Анализ тональности:
"Проанализируй тональность текста. Ответь JSON: {sentiment, confidence, summary}"

Классификация:
"Классифицируй тему обращения. Варианты: сотрудничество, вакансия, проект, вопрос, жалоба, общий"

Генерация ответа:
"Сгенерируй профессиональный ответ на обращение с формы обратной связи. Отвечай на русском языке."
```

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

- **Логи**: `data/logs/requests.log` - Все запросы (JSON)
- **Контакты**: `data/storage/contacts.json` - Заявки с AI-анализом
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

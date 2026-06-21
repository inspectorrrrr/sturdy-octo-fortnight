# AGENTS.md

Developer Landing API - FastAPI бэкенд с AI-анализом формы обратной связи.

## Команды

```bash
# Установка зависимостей (требуется Python 3.11+ с pip)
pip install -r requirements.txt

# Запуск сервера (режим разработки с авто-перезагрузкой)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Запуск сервера (продакшен)
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Проверка типов
mypy app/

# Линтинг
ruff check app/

# Форматирование
ruff format app/
```

## Архитектура

Слоистая: Routes → Services → Repositories

- `app/main.py` - FastAPI приложение, CORS, обработчики ошибок, подключение роутеров, раздача статики
- `app/config.py` - Pydantic Settings, читает `.env` при импорте
- `app/api/routes/` - Тонкие обработчики маршрутов, только валидация
- `app/services/` - Оркестрация бизнес-логики
- `app/repositories/` - Файловое хранение (JSON)
- `app/models/` - Pydantic схемы запросов/ответов
- `app/utils/` - Rate limiter (файловый), логгер запросов

## Ключевые паттерны

- **AI (OpenAI + fallback)**: `ai_service.py` - при наличии `OPENAI_API_KEY` использует OpenAI API, иначе локальный анализ на основе правил
- **Email fallback**: `email_service.py` - молча пропускает, если SMTP не настроен (логирует ошибку)
- **Rate limiting**: Файловый (`data/storage/rate_limit.json`), по IP, настраивается через env
- **Логирование**: Все запросы в `data/logs/requests.log` в формате JSON

## Хранение данных

Всё файловое, БД не требуется:

- `data/logs/requests.log` - Логи запросов (JSON)
- `data/storage/contacts.json` - Заявки с формы
- `data/storage/rate_limit.json` - Состояние rate limit (создается автоматически)

## Настройка окружения

Скопировать `.env.example` в `.env`. Обязательно для почты:

- `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM`, `EMAIL_TO`

Опционально для AI (без ключа работает локальный анализ):

- `OPENAI_API_KEY`

## Тестирование API

```bash
# Отправить форму обратной связи
curl -X POST http://localhost:8000/api/contact \
  -H "Content-Type: application/json" \
  -d '{"name":"Тест","phone":"+79001234567","email":"test@example.com","comment":"Привет мир это тестовое сообщение"}'

# Проверка статуса
curl http://localhost:8000/api/health

# Метрики
curl http://localhost:8000/api/metrics

# Swagger документация
open http://localhost:8000/docs
```

## Важные замечания

- `app/config.py` использует `pydantic-settings` - настройки загружаются один раз при импорте; изменение `.env` требует перезапуска
- Rate limiter создает `data/storage/` автоматически, но `data/logs/` должен существовать (создается при инициализации логгера)
- CORS origins должен быть валидным JSON-массивом в `.env`: `CORS_ORIGINS=["http://localhost:3000"]`
- Почта использует STARTTLS на порту 587 (не SSL на 465)

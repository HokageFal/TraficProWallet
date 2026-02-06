# Orders Management API

FastAPI сервис для управления заказами с асинхронной обработкой событий и кешированием.

## Архитектура

Проект использует микросервисную архитектуру:

- **API Service** - FastAPI сервер с JWT аутентификацией
- **PostgreSQL** - основная база данных
- **Redis** - кеширование и брокер для Celery
- **RabbitMQ** - очередь сообщений для событий
- **Consumer** - слушатель событий из RabbitMQ
- **Celery Worker** - обработчик фоновых задач

### Поток данных

1. API создает заказ в PostgreSQL
2. Заказ кешируется в Redis (TTL 5 минут)
3. Событие отправляется в RabbitMQ
4. Consumer получает событие и запускает Celery задачу
5. Worker обрабатывает заказ асинхронно

## Установка и запуск

### Требования

- Docker
- Docker Compose

### Запуск

```bash
docker-compose up --build
```

Сервисы будут доступны на портах:
- API: http://localhost:8000
- PostgreSQL: 5432
- Redis: 6379
- RabbitMQ: 5672 (AMQP), 15672 (Management UI)

### Миграции

Миграции применяются автоматически при старте API.

Создать новую миграцию:
```bash
docker-compose exec api alembic revision --autogenerate -m "описание"
docker-compose exec api alembic upgrade head
```

## API Документация

Swagger UI: http://localhost:8000/docs

### Основные эндпоинты

**Аутентификация:**
- `POST /register/` - регистрация
- `POST /token/` - получение JWT токена (OAuth2)
- `POST /login/` - получение токена (JSON)

**Заказы (требуется токен):**
- `POST /orders/` - создать заказ
- `GET /orders/` - список заказов пользователя
- `GET /orders/{order_id}/` - получить заказ
- `PATCH /orders/{order_id}/` - обновить статус

### Примеры

Регистрация:
```bash
curl -X POST http://localhost:8000/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.com", "password": "password123"}'
```

Логин:
```bash
curl -X POST http://localhost:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.com", "password": "password123"}'
```

Создание заказа:
```bash
curl -X POST http://localhost:8000/orders/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "items": [{"product_id": 1, "name": "Laptop", "quantity": 1, "price": 1200}],
    "total_price": 1200
  }'
```

## Rate Limiting

- Регистрация: 5 запросов/минуту
- Логин: 10 запросов/минуту
- Создание заказа: 20 запросов/минуту
- Получение заказов: 30 запросов/минуту

## Мониторинг

Логи:
```bash
docker-compose logs -f api
docker-compose logs -f worker
docker-compose logs -f consumer
```

RabbitMQ Management: http://localhost:15672 (guest/guest)

Проверка здоровья:
```bash
curl http://localhost:8000/health
```

## Остановка

```bash
docker-compose down
```

Удалить данные:
```bash
docker-compose down -v
```

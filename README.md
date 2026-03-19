# Notification Service

Сервис на основе FastAPI для получения и трансляции событий о состоянии заданий от внешних сервисов.

## Возможности

- **HTTP-эндпоинт событий**: Получение событий о состоянии заданий от внешних сервисов
- **Валидация событий**: Автоматическая валидация структуры и данных событий
- **Хранение состояний**: Хранение последних состояний заданий в памяти
- **Поддержка WebSocket**: Обновления заданий в реальном времени через WebSocket-соединения

## Установка

```bash
# Сборка Docker-образа
docker build -t notification-service .

# Запуск контейнера
docker run -p 8000:8000 notification-service
```

API будет доступен по адресу `http://localhost:8000`

Интерактивная документация API доступна по адресу:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API-эндпоинты

### POST /events

Отправка события о состоянии задания в сервис уведомлений.

#### Тело запроса

| Поле      | Тип    | Обязательный | Описание                                     |
|-----------|--------|--------------|----------------------------------------------|
| type      | string | Да          | Тип события (`job.started`, `job.progress`, `job.finished`) |
| product   | string | Да          | Идентификатор продукта (например, "import", "export") |
| job_id    | string | Да          | Уникальный идентификатор задания             |
| timestamp | string | Да          | Временная метка в формате ISO 8601           |
| payload   | object | Да          | Данные, специфичные для события (см. ниже)   |

#### Поле payload по типу события

**job.started**
```json
{
  "status": "started"
}
```

**job.progress**
```json
{
  "status": "running",
  "progress": 50
}
```

**job.finished**
```json
{
  "status": "success",
  "download_url": "https://example.com/file"
}
```

или

```json
{
  "status": "failed"
}
```

#### Ответ

**Успех (200)**
```json
{
  "status": "accepted",
  "job_id": "job-123"
}
```

**Ошибка (400)**
```json
{
  "detail": "Сообщение об ошибке, описывающее проблему валидации"
}
```

**Ошибка (422)**
```json
{
  "detail": [
    {
      "loc": ["body", "имя_поля"],
      "msg": "поле обязательно",
      "type": "value_error.missing"
    }
  ]
}
```

#### Примеры запросов

**Запуск задания**
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.started",
    "product": "import",
    "job_id": "job-123",
    "timestamp": "2024-01-01T12:00:00Z",
    "payload": {"status": "started"}
  }'
```

**Прогресс задания**
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.progress",
    "product": "import",
    "job_id": "job-123",
    "timestamp": "2024-01-01T12:05:00Z",
    "payload": {"status": "running", "progress": 50}
  }'
```

**Завершение задания (успех)**
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.finished",
    "product": "import",
    "job_id": "job-123",
    "timestamp": "2024-01-01T12:10:00Z",
    "payload": {"status": "success", "download_url": "https://example.com/file"}
  }'
```

**Завершение задания (ошибка)**
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.finished",
    "product": "import",
    "job_id": "job-123",
    "timestamp": "2024-01-01T12:10:00Z",
    "payload": {"status": "failed"}
  }'
```

### GET /

Эндпоинт проверки работоспособности.

**Ответ**
```json
{
  "message": "Notification Service API"
}
```

### WebSocket /ws

WebSocket-эндпоинт для обновлений состояния заданий в реальном времени. Клиенты могут подписаться на получение обновлений для конкретных заданий.

#### Процесс подключения

1. Подключение к `ws://localhost:8000/ws`
2. Отправка сообщения подписки для указания задания для отслеживания
3. Получение текущего состояния задания (если доступно)
4. Получение событий в реальном времени по мере их поступления

#### Сообщение подписки

Отправьте это сообщение сразу после подключения:

```json
{
  "action": "subscribe",
  "job_id": "job-123"
}
```

#### Сообщения сервера

**Состояние задания** (отправляется сразу после подписки, если состояние существует)

```json
{
  "job_id": "job-123",
  "product": "import",
  "status": "running",
  "progress": 50,
  "download_url": null,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Событие** (отправляется при поступлении новых событий)

```json
{
  "type": "job.progress",
  "product": "import",
  "job_id": "job-123",
  "timestamp": "2024-01-01T12:05:00Z",
  "payload": {
    "status": "running",
    "progress": 75
  }
}
```

#### Пример WebSocket-клиента (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

// Подписка на обновления задания
ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    job_id: 'job-123'
  }));
};

// Обработка входящих сообщений
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Получено:', data);
};

// Обработка ошибок
ws.onerror = (error) => {
  console.error('Ошибка WebSocket:', error);
};

// Обработка закрытия соединения
ws.onclose = () => {
  console.log('WebSocket-соединение закрыто');
};
```

#### Пример WebSocket-клиента (Python)

```python
import asyncio
import websockets

async def listen_to_job(job_id: str):
    uri = "ws://localhost:8000/ws"
    async with websockets.connect(uri) as websocket:
        # Подписка на обновления задания
        subscribe_message = {
            "action": "subscribe",
            "job_id": job_id
        }
        await websocket.send(subscribe_message)

        # Прослушивание сообщений
        async for message in websocket:
            data = json.loads(message)
            print(f"Получено: {data}")

# Запуск клиента
asyncio.run(listen_to_job("job-123"))
```

#### Обработка ошибок

WebSocket-соединение будет закрыто с кодом ошибки, если:

- **Неверный формат сообщения**: Код закрытия 1008 с деталями ошибки
- **Отсутствует job_id**: Код закрытия 1008 с деталями ошибки
- **Неверное действие**: Код закрытия 1008 с деталями ошибки
- **Внутренняя ошибка сервера**: Код закрытия 1011

#### Примечания

- Каждое WebSocket-соединение может подписаться только на один job_id
- Несколько соединений могут подписаться на один и тот же job_id
- Клиенты получают только события для job_id, на который они подписались
- Соединения автоматически очищаются при отключении
- Явная отписка не требуется — просто закройте соединение

## Дальнейшие шаги
В production-версии системы я бы:

- Использовала **Kafka** как брокер сообщений между сервисом-источником событий и сервисом уведомлений
- Использовала **Redis** для хранения текущего состояния задач и **PostgreSQL**  для долгосрочного. Redis хранит `job:{job_id}` → текущее состояние (hash), PostgreSQL хранит таблицу `job_events` с полной историей. При подписке клиента состояние читается из Redis, при необходимости восстановления — replay из PostgreSQL.
- Каждое событие будет нести уникальный `event_id`. При обработке проверяем по Redis SET или по уникальному индексу в PostgreSQL — если событие уже обработано, пропускаем.
- Для аутентификации по HTTP-эндпойнту использовала бы API-ключи, по websocket-эндпойнту — JWT-токен, передаваемый при подключении как query-параметр.
- Гарантии доставки — событие считается обработанным только после успешной записи в Redis и PostgreSQL. На случай, если соединение оборвётся на стороне WebSocket, при переподключении клиент получает последнее состояние из Redis.
- Горизонтальное масштабирование — использовала бы **Redis Pub/Sub** как внутренний канал связи между разными инстансами сервиса. Каждый инстанс при получении события публикует его в Redis-канал `notifications:{job_id}`. Все инстансы подписаны на каналы активных задач и пробрасывают обновления своим локальным WebSocket-клиентам. 
# Design: Add HTTP Events Endpoint

## Architecture Overview

```mermaid
flowchart TD
    A[External Service] -->|POST /events| B[FastAPI Endpoint]
    B --> C[Event Validation]
    C -->|Valid| D[Event Processor]
    C -->|Invalid| E[Error Response 400/422]
    D --> F[Job State Store]
    D --> G[WebSocket Manager]
    F --> H[In-Memory Storage]
    G -->|Future| I[WebSocket Clients]
    B -->|Success 200| J[Response]
```

## Component Design

### 1. Data Models (app/models/)

#### EventBase
```python
class EventBase(BaseModel):
    type: EventType
    product: str
    job_id: str
    timestamp: datetime
    payload: dict
```

#### EventType Enum
```python
class EventType(str, Enum):
    JOB_STARTED = "job.started"
    JOB_PROGRESS = "job.progress"
    JOB_FINISHED = "job.finished"
```

#### JobStatus Enum
```python
class JobStatus(str, Enum):
    STARTED = "started"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
```

#### JobState
```python
class JobState(BaseModel):
    job_id: str
    product: str
    status: JobStatus
    progress: int | None = None
    download_url: str | None = None
    timestamp: datetime
```

### 2. State Storage (app/services/)

#### JobStateStore
- **Purpose**: In-memory storage for latest job states
- **Implementation**: Simple dictionary wrapper
- **Thread Safety**: Not required for initial implementation (single-threaded FastAPI)
- **Future**: Replace with Redis or database for persistence

```python
class JobStateStore:
    def __init__(self):
        self._states: dict[str, JobState] = {}

    def get(self, job_id: str) -> JobState | None:
        return self._states.get(job_id)

    def set(self, job_id: str, state: JobState) -> None:
        self._states[job_id] = state

    def delete(self, job_id: str) -> None:
        self._states.pop(job_id, None)
```

### 3. Event Processor (app/services/)

#### EventProcessor
- **Purpose**: Process events and update job state
- **Logic**:
  - `job.started`: Create new state with status=STARTED
  - `job.progress`: Update existing state with progress and status=RUNNING
  - `job.finished`: Update existing state with final status and optional download_url

```python
class EventProcessor:
    def __init__(self, store: JobStateStore):
        self._store = store

    def process_event(self, event: EventBase) -> JobState:
        match event.type:
            case EventType.JOB_STARTED:
                return self._handle_started(event)
            case EventType.JOB_PROGRESS:
                return self._handle_progress(event)
            case EventType.JOB_FINISHED:
                return self._handle_finished(event)
```

### 4. WebSocket Manager (app/services/)

#### WebSocketManager
- **Purpose**: Broadcast events to subscribed clients
- **Implementation**: Placeholder for future WebSocket implementation
- **Method**: `broadcast(job_id: str, event: EventBase)`

```python
class WebSocketManager:
    async def broadcast(self, job_id: str, event: EventBase) -> None:
        # Placeholder - will be implemented in WebSocket change
        pass
```

### 5. HTTP Endpoint (app/routers/)

#### Events Router
- **Route**: `POST /events`
- **Request Body**: JSON event data
- **Response**: 200 with success message
- **Error Handling**:
  - 400: Validation errors
  - 422: Malformed JSON
  - 500: Unexpected errors

```python
@router.post("/events", status_code=200)
async def create_event(
    event: EventBase,
    processor: EventProcessor = Depends(get_processor),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
) -> dict:
    state = processor.process_event(event)
    await ws_manager.broadcast(event.job_id, event)
    return {"status": "accepted", "job_id": event.job_id}
```

## Directory Structure

```
app/
├── __init__.py
├── main.py              # FastAPI app setup
├── models/
│   ├── __init__.py
│   ├── events.py        # Event models
│   └── state.py         # JobState model
├── services/
│   ├── __init__.py
│   ├── processor.py     # EventProcessor
│   ├── store.py         # JobStateStore
│   └── websocket.py     # WebSocketManager (placeholder)
└── routers/
    ├── __init__.py
    └── events.py        # Events router
```

## Design Decisions

### 1. In-Memory Storage
**Decision**: Use simple dictionary for state storage
**Rationale**:
- Simplest implementation for MVP
- No external dependencies
- Fast access
- Can be replaced with Redis/database later

### 2. Pydantic Models
**Decision**: Use Pydantic for validation and serialization
**Rationale**:
- FastAPI native support
- Automatic validation
- JSON serialization/deserialization
- Type safety

### 3. Event Type Matching
**Decision**: Use Python 3.10+ match/case for event handling
**Rationale**:
- Clean, readable code
- Exhaustive pattern matching
- Future-proof for new event types

### 4. Separation of Concerns
**Decision**: Separate models, services, and routers
**Rationale**:
- Testability
- Maintainability
- Clear boundaries between layers

### 5. WebSocket Placeholder
**Decision**: Create placeholder WebSocket manager
**Rationale**:
- Clear interface for future implementation
- No blocking on WebSocket feature
- Easy to integrate later

## Error Handling Strategy

| Error Type | HTTP Status | Response Body |
|------------|-------------|---------------|
| Missing required field | 400 | `{"detail": "Field 'type' is required"}` |
| Invalid event type | 400 | `{"detail": "Invalid event type: 'invalid'"}` |
| Invalid timestamp | 400 | `{"detail": "Invalid timestamp format"}` |
| Malformed JSON | 422 | FastAPI default validation error |
| Unexpected error | 500 | `{"detail": "Internal server error"}` |

## Testing Strategy

### Unit Tests
- Test each Pydantic model validation
- Test JobStateStore operations
- Test EventProcessor for each event type
- Test WebSocketManager placeholder

### Integration Tests
- Test endpoint with valid events
- Test endpoint with invalid events
- Test state persistence across events
- Test error responses

### Test Coverage Target
- Minimum 80% code coverage
- All happy paths covered
- All error paths covered

## Future Considerations

### 1. Database Persistence
- Replace in-memory storage with PostgreSQL or Redis
- Add event history tracking
- Support for event replay

### 2. Authentication
- Add API key or JWT authentication
- Rate limiting per client

### 3. Batch Processing
- Support for multiple events in single request
- Transaction support for batch operations

### 4. Monitoring
- Add metrics for event processing
- Logging for debugging
- Health check endpoint

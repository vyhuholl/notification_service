# Design: Add WebSocket Endpoint

## Architecture Overview

```mermaid
flowchart TD
    A[WebSocket Client] -->|GET /ws| B[WebSocket Endpoint]
    B -->|Connected| C[Connection Manager]
    A -->|subscribe message| C
    C -->|get state| D[JobStateStore]
    D -->|return state| C
    C -->|send initial state| A
    E[POST /events] -->|broadcast| F[WebSocketManager]
    F -->|find subscribers| C
    F -->|send event| A
    A -->|disconnect| C
    C -->|cleanup| C
```

## Component Design

### 1. WebSocket Message Models

#### SubscribeMessage
```python
class SubscribeMessage(BaseModel):
    """Message from client to subscribe to job updates."""
    action: Literal["subscribe"]
    job_id: str
```

#### WSMessage (Union Type)
```python
WSMessage = SubscribeMessage | EventBase | JobState
```

### 2. WebSocket Manager (app/services/websocket.py)

Replace the placeholder implementation with a full implementation:

#### Connection Tracking
- `_connections: dict[str, set[WebSocket]]` - Maps job_id to set of active WebSocket connections
- `_job_mapping: dict[WebSocket, str]` - Maps WebSocket connection to subscribed job_id (for cleanup)

#### Methods
```python
class WebSocketManager:
    async def subscribe(self, job_id: str, websocket: WebSocket) -> None:
        """Subscribe a WebSocket connection to a job."""
        # Add connection to job's subscriber set
        # Store reverse mapping for cleanup

    async def unsubscribe(self, websocket: WebSocket) -> None:
        """Remove a connection from all subscriptions."""

    async def broadcast(self, job_id: str, event: EventBase) -> None:
        """Broadcast an event to all subscribers of a job."""
        # Get all connections for this job_id
        # Send event to each connection
        # Handle connection errors gracefully

    async def send_state(self, websocket: WebSocket, state: JobState) -> None:
        """Send a job state to a specific connection."""
```

### 3. WebSocket Router (app/routers/websocket.py)

Create a new router for WebSocket functionality:

#### WebSocket Endpoint
```python
@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    ws_manager: WebSocketManager = Depends(get_ws_manager),
    store: JobStateStore = Depends(get_store),
) -> None:
    """WebSocket endpoint for real-time job updates."""
    # Accept connection
    # Wait for subscribe message
    # Validate subscribe message
    # Send current state if available
    # Keep connection alive and handle incoming messages
    # Cleanup on disconnect
```

#### Message Handling Logic
```python
async def handle_subscribe_message(
    message: dict,
    websocket: WebSocket,
    ws_manager: WebSocketManager,
    store: JobStateStore,
) -> None:
    """Handle a subscribe message from client."""
    # Validate message structure
    # Subscribe connection to job_id
    # Get current state from store
    # Send state to client if exists
```

### 4. Application Integration (app/main.py)

```python
from app.routers import websocket_router

app.include_router(websocket_router)
```

## Directory Structure

```
app/
├── __init__.py
├── main.py              # Add websocket_router
├── models/
│   ├── __init__.py
│   ├── events.py        # Existing - EventBase
│   ├── state.py         # Existing - JobState
│   └── websocket.py     # NEW - SubscribeMessage, WSMessage
├── services/
│   ├── __init__.py
│   ├── processor.py     # Existing - EventProcessor
│   ├── store.py         # Existing - JobStateStore
│   └── websocket.py     # UPDATE - Full WebSocketManager implementation
└── routers/
    ├── __init__.py
    ├── events.py        # Existing - HTTP endpoint
    └── websocket.py     # NEW - WebSocket endpoint
```

## Data Flow

### 1. Client Subscription Flow
```
Client                          Server
  |                               |
  |--- GET /ws ------------------>|
  |<-- Connection Accepted -------|
  |                               |
  |--- {action: "subscribe",     |
  |     job_id: "123"} ---------->|
  |                               |
  |                               |-- Get state from store
  |                               |
  |<-- {job_id: "123",           |
  |      status: "running",       |
  |      ...} (if exists) --------|
  |                               |
  |--- (connection kept alive) --|
```

### 2. Event Broadcast Flow
```
HTTP Endpoint                  WebSocket Manager
     |                                 |
     |-- broadcast(job_id, event) --->|
     |                                 |
     |-- Get subscribers for job_id --|
     |                                 |
     |-- Send event to each --------->|
     |    subscriber                  |
```

## Design Decisions

### 1. Single Subscription Per Connection
**Decision**: Each WebSocket connection subscribes to exactly one job_id
**Rationale**:
- Simplifies implementation
- Clear mapping between connection and job
- Easy cleanup on disconnect
- Most use cases only need one job per connection

### 2. Send State Immediately on Subscribe
**Decision**: Send current job state immediately after successful subscription
**Rationale**:
- Clients get current state without waiting for new events
- Avoids race conditions where client connects after events
- Better user experience - instant feedback

### 3. Graceful Error Handling
**Decision**: Remove failed connections from subscribers without affecting others
**Rationale**:
- One bad connection shouldn't break broadcasts
- Automatic cleanup of dead connections
- Resilient to network issues

### 4. JSON Message Format
**Decision**: Use JSON for all WebSocket messages
**Rationale**:
- Consistent with HTTP endpoint
- Easy to debug
- Language-agnostic
- FastAPI native support

### 5. No Explicit Unsubscribe
**Decision**: Clients unsubscribe by closing the connection
**Rationale**:
- Simpler protocol
- WebSocket close is natural unsubscribe
- Less message handling complexity

## Message Formats

### Subscribe Request (Client → Server)
```json
{
  "action": "subscribe",
  "job_id": "123"
}
```

### Job State (Server → Client)
```json
{
  "job_id": "123",
  "product": "import",
  "status": "running",
  "progress": 50,
  "download_url": null,
  "timestamp": "2026-03-18T22:00:00Z"
}
```

### Event (Server → Client)
```json
{
  "type": "job.progress",
  "product": "import",
  "job_id": "123",
  "timestamp": "2026-03-18T22:01:00Z",
  "payload": {
    "status": "running",
    "progress": 50
  }
}
```

## Error Handling Strategy

| Error Type | Handling |
|------------|----------|
| Invalid message format | Send error message, close connection |
| Missing job_id | Send error message, close connection |
| Invalid action | Send error message, close connection |
| Connection error | Remove from subscribers, log error |
| State not found | No error - simply don't send state |

## Testing Strategy

### Unit Tests
- Test WebSocketManager.subscribe()
- Test WebSocketManager.unsubscribe()
- Test WebSocketManager.broadcast()
- Test WebSocketManager.send_state()
- Test SubscribeMessage validation

### Integration Tests
- Test full subscription flow
- Test state sent on subscription
- Test event broadcasting
- Test connection cleanup on disconnect
- Test multiple subscribers for same job

### Test Coverage Target
- Minimum 80% code coverage
- All happy paths covered
- All error paths covered

## Future Considerations

### 1. Authentication
- Add JWT or API key validation on connection
- Associate connections with user accounts
- Restrict access to specific jobs

### 2. Multiple Subscriptions
- Allow single connection to subscribe to multiple jobs
- Add unsubscribe message type
- More complex connection management

### 3. Message Queuing
- Queue messages for disconnected clients
- Replay missed events on reconnection
- Requires persistent storage

### 4. Connection Limits
- Limit connections per client
- Limit subscribers per job
- Rate limiting for messages

### 5. Heartbeat/Ping-Pong
- Implement periodic ping to detect dead connections
- Automatic cleanup of stale connections

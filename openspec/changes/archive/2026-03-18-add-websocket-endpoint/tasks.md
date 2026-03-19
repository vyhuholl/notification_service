# Tasks: Add WebSocket Endpoint

## Implementation Tasks

### 1. Define WebSocket Message Models

- [x] Create Pydantic model for subscribe message (`SubscribeMessage`)
  - Fields: `action` (literal "subscribe"), `job_id`
- [x] Create union type for WebSocket messages (`WSMessage`)
  - Union of `SubscribeMessage`, `EventBase`, `JobState`
- [x] Add models to `app/models/websocket.py`
- [x] Export models from `app/models/__init__.py`

### 2. Implement WebSocket Manager

- [x] Update `WebSocketManager` class in `app/services/websocket.py`
  - Replace placeholder methods with full implementation
  - Add `_connections: dict[str, set[WebSocket]]` for job_id to connections mapping
  - Add `_job_mapping: dict[WebSocket, str]` for connection to job_id mapping
- [x] Implement `subscribe(job_id, websocket)` method
  - Add connection to job's subscriber set
  - Store reverse mapping for cleanup
- [x] Implement `unsubscribe(websocket)` method
  - Remove connection from all subscriptions
  - Clean up reverse mapping
- [x] Implement `broadcast(job_id, event)` method
  - Get all connections for the job_id
  - Send event to each connection
  - Handle connection errors gracefully (remove failed connections)
- [x] Implement `send_state(websocket, state)` method
  - Send job state to a specific connection
  - Handle serialization errors

### 3. Create WebSocket Router

- [x] Create `app/routers/websocket.py` file
- [x] Create `websocket_router` with prefix `/ws`
- [x] Implement `GET /ws` WebSocket endpoint
  - Accept WebSocket connection
  - Wait for subscribe message from client
  - Validate message structure
  - Call `ws_manager.subscribe()`
  - Get current state from `JobStateStore`
  - Send state to client if exists
  - Keep connection alive and handle incoming messages
  - Call `ws_manager.unsubscribe()` on disconnect
- [x] Add helper function `handle_subscribe_message()`
  - Parse and validate subscribe message
  - Validate required fields
  - Return job_id or raise error

### 4. Update Application Structure

- [x] Update `app/main.py` to include websocket_router
- [x] Export `websocket_router` from `app/routers/__init__.py`

### 5. Update HTTP Endpoint Integration

- [x] Verify `POST /events` endpoint calls `ws_manager.broadcast()`
  - Already implemented in previous change
  - Ensure it works with new WebSocketManager implementation

### 6. Write Tests

#### Unit Tests for WebSocketManager
- [x] Test `subscribe()` adds connection to correct job_id
- [x] Test `subscribe()` stores reverse mapping
- [x] Test `unsubscribe()` removes connection from all jobs
- [x] Test `unsubscribe()` cleans up reverse mapping
- [x] Test `broadcast()` sends event to all subscribers
- [x] Test `broadcast()` handles connection errors gracefully
- [x] Test `broadcast()` removes failed connections
- [x] Test `send_state()` sends state to connection

#### Unit Tests for Models
- [x] Test `SubscribeMessage` validation
- [x] Test `SubscribeMessage` requires "subscribe" action
- [x] Test `SubscribeMessage` requires job_id

#### Integration Tests for WebSocket Endpoint
- [x] Test WebSocket connection is accepted
- [x] Test subscribe message with valid job_id
- [x] Test subscribe message sends current state if exists
- [x] Test subscribe message works when no state exists
- [x] Test invalid subscribe message format
- [x] Test missing job_id in subscribe message
- [x] Test invalid action in subscribe message
- [x] Test connection cleanup on disconnect
- [x] Test event broadcast to single subscriber
- [x] Test event broadcast to multiple subscribers
- [x] Test subscriber only receives events for their job_id

#### Test Fixtures
- [x] Create WebSocket client fixture for testing
- [x] Create WebSocketManager fixture
- [x] Create mock WebSocket fixture

### 7. Documentation

- [x] Add docstrings to all new functions and classes
- [x] Update README.md with WebSocket endpoint documentation
- [x] Add WebSocket connection examples in documentation
- [x] Document message formats (subscribe, event, state)

## Order of Execution

1. Define WebSocket Message Models
2. Implement WebSocket Manager
3. Create WebSocket Router
4. Update Application Structure
5. Update HTTP Endpoint Integration (verification only)
6. Write Tests (unit tests first, then integration)
7. Documentation

## Summary

The implementation will add WebSocket functionality to the notification service, allowing clients to subscribe to real-time job updates. This includes:

- WebSocket message models for subscribe messages
- Full implementation of WebSocketManager with connection tracking and broadcasting
- WebSocket endpoint at `GET /ws` for client connections
- Integration with existing HTTP endpoint for event broadcasting
- Comprehensive test suite with 80%+ code coverage
- Complete documentation

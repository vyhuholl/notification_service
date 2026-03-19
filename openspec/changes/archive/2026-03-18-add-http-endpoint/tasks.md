# Tasks: Add HTTP Events Endpoint

## Implementation Tasks

### 1. Define Data Models

- [x] Create Pydantic model for event base structure (`EventBase`)
  - Fields: `type`, `product`, `job_id`, `timestamp`, `payload`
- [x] Create Pydantic model for each event type
  - `JobStartedEvent` with `payload.status`
  - `JobProgressEvent` with `payload.progress`, `payload.status`
  - `JobFinishedEvent` with `payload.status`, optional `payload.download_url`
- [x] Create enum for event types (`EventType`)
- [x] Create enum for job statuses (`JobStatus`)

### 2. Create State Storage

- [x] Create in-memory storage class (`JobStateStore`)
  - Dictionary mapping `job_id` to `JobState`
  - Methods: `get(job_id)`, `set(job_id, state)`, `delete(job_id)`
- [x] Create `JobState` model to store latest state
  - Fields: `job_id`, `product`, `status`, `progress`, `download_url`, `timestamp`

### 3. Implement Event Processing Logic

- [x] Create event processor service (`EventProcessor`)
  - Method: `process_event(event)` -> `JobState`
  - Handle each event type appropriately
  - Update state based on event type
- [x] Implement validation logic
  - Validate required fields
  - Validate event type
  - Validate timestamp format

### 4. Create HTTP Endpoint

- [x] Create FastAPI router for events (`events_router`)
- [x] Implement `POST /events` endpoint
  - Accept JSON body
  - Validate using Pydantic models
  - Process event through `EventProcessor`
  - Store state in `JobStateStore`
  - Return 200 with success message
- [x] Add error handling
  - Return 400 for validation errors
  - Return 422 for malformed JSON
  - Return 500 for unexpected errors

### 5. Add WebSocket Broadcast Placeholder

- [x] Create placeholder for WebSocket manager (`WebSocketManager`)
  - Method: `broadcast(job_id, event)`
  - Store for later WebSocket implementation
- [x] Integrate broadcast call into endpoint

### 6. Setup Application Structure

- [x] Create `app/models/` directory for Pydantic models
- [x] Create `app/services/` directory for business logic
- [x] Create `app/routers/` directory for API routes
- [x] Update `app/main.py` to include events router

### 7. Write Tests

- [x] Create test fixtures for event data
- [x] Test happy path for each event type
  - `job.started` event
  - `job.progress` event
  - `job.finished` event
- [x] Test validation errors
  - Missing required fields
  - Invalid event type
  - Invalid timestamp
- [x] Test state storage and retrieval
- [x] Test error responses
- [x] Ensure 80%+ code coverage (achieved 95%)

### 8. Documentation

- [x] Add docstrings to all functions and classes
- [x] Update README with endpoint documentation
- [x] Add example requests in documentation

## Order of Execution

1. ~~Define Data Models~~ ✅
2. ~~Create State Storage~~ ✅
3. ~~Implement Event Processing Logic~~ ✅
4. ~~Setup Application Structure~~ ✅
5. ~~Create HTTP Endpoint~~ ✅
6. ~~Add WebSocket Broadcast Placeholder~~ ✅
7. ~~Write Tests~~ ✅
8. ~~Documentation~~ ✅

## Summary

All 26 tasks have been completed successfully. The implementation includes:

- Complete data models with Pydantic validation
- In-memory state storage
- Event processing logic
- FastAPI HTTP endpoint at `POST /events`
- WebSocket placeholder for future implementation
- Comprehensive test suite with 95% code coverage
- Full documentation in README.md

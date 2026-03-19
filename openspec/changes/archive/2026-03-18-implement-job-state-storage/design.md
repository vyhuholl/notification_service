# Design: Implement Job State Storage

## Architecture Overview

```mermaid
flowchart TD
    A[External Service] -->|POST /events| B[FastAPI Endpoint]
    B --> C[Event Validation]
    C -->|Valid| D[Event Processor]
    C -->|Invalid| E[Error Response 400/422]
    D --> F[JobState Model]
    F --> G[JobStateStore]
    G --> H[In-Memory Storage]
    D --> I[WebSocket Manager]
    B -->|Success 200| J[Response]
```

## Component Design

### 1. JobState Model (app/models/state.py)

#### Current State
```python
class JobState(BaseModel):
    job_id: str = Field(..., min_length=1)
    product: str = Field(..., min_length=1)
    status: JobStatus
    progress: int | None = Field(None, ge=0, le=100)
    download_url: str | None = None
    timestamp: datetime
```

#### Target State
```python
class JobState(BaseModel):
    """Model representing the latest state of a job.

    Attributes:
        job_id: Unique job identifier.
        product: Product identifier (e.g., "import", "export").
        status: Current job status.
        progress: Progress percentage (0-100), None if not applicable.
        updated_at: ISO 8601 timestamp of the last state update.
    """

    job_id: str = Field(..., min_length=1)
    product: str = Field(..., min_length=1)
    status: JobStatus
    progress: int | None = Field(None, ge=0, le=100)
    updated_at: datetime
```

**Changes:**
- Rename `timestamp` field to `updated_at`
- Remove `download_url` field
- Update docstring to reflect the new field name

### 2. EventProcessor (app/services/processor.py)

#### Changes Required

The `EventProcessor` creates `JobState` instances in three handler methods. Each needs to be updated:

**_handle_started method:**
```python
def _handle_started(self, event: EventBase) -> JobState:
    state = JobState(
        job_id=event.job_id,
        product=event.product,
        status=JobStatus.STARTED,
        progress=0,
        updated_at=event.timestamp,  # Changed from timestamp
    )
    self._store.set(event.job_id, state)
    return state
```

**_handle_progress method:**
```python
def _handle_progress(self, event: EventBase) -> JobState:
    progress = event.payload.get("progress")
    if progress is None:
        raise ValueError(
            "Progress value is required for job.progress event"
        )

    state = JobState(
        job_id=event.job_id,
        product=event.product,
        status=JobStatus.RUNNING,
        progress=progress,
        updated_at=event.timestamp,  # Changed from timestamp
    )
    self._store.set(event.job_id, state)
    return state
```

**_handle_finished method:**
```python
def _handle_finished(self, event: EventBase) -> JobState:
    status_str = event.payload.get("status")
    if status_str is None:
        raise ValueError("Status value is required for job.finished event")

    try:
        status = JobStatus(status_str)
    except ValueError as e:
        raise ValueError(f"Invalid status value: {status_str}") from e

    # Note: download_url is no longer stored in JobState
    state = JobState(
        job_id=event.job_id,
        product=event.product,
        status=status,
        progress=None,
        updated_at=event.timestamp,  # Changed from timestamp
    )
    self._store.set(event.job_id, state)
    return state
```

**Important Note:** The `download_url` from the event payload is no longer stored in the `JobState` model. The event models in `app/models/events.py` remain unchanged - they can still include `download_url` in their payloads, but it will not be persisted in the job state.

### 3. Test Updates

#### tests/test_store.py
All `JobState` instantiations need to be updated:
- Replace `timestamp=sample_timestamp` with `updated_at=sample_timestamp`
- Remove `download_url=None` parameter

#### tests/test_processor.py
All assertions and instantiations need to be updated:
- Replace `state.timestamp` with `state.updated_at`
- Remove `assert state.download_url is None` assertions
- Remove `download_url` parameter from `JobState` instantiations

#### tests/conftest.py
No changes required - fixtures provide event data, not `JobState` instances.

## Impact Analysis

### Files Modified
1. `app/models/state.py` - Update `JobState` model
2. `app/services/processor.py` - Update three handler methods

### Files with Test Updates
1. `tests/test_store.py` - Update `JobState` instantiations
2. `tests/test_processor.py` - Update assertions and instantiations

### Files Not Modified
- `app/services/store.py` - No changes needed (uses `JobState` generically)
- `app/models/events.py` - Event models remain unchanged
- `tests/conftest.py` - Fixtures remain unchanged
- `tests/test_models.py` - Tests event models, not `JobState`
- `tests/test_api.py` - Tests API endpoints, not model internals

## Migration Strategy

Since this is an in-memory store with no persistence:
1. Update the `JobState` model first
2. Update the `EventProcessor` to use the new field names
3. Update all tests to use the new field names
4. Run tests to verify no regressions

No data migration is needed as the storage is in-memory and transient.

## Backward Compatibility

This is a **breaking change** for:
- Any code directly accessing `JobState.timestamp` - must use `JobState.updated_at`
- Any code directly accessing `JobState.download_url` - this field is removed

However, since this is an internal service with no external API contracts depending on these fields, the impact is limited to the codebase itself.

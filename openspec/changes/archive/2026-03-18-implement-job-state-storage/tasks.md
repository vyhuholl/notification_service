# Tasks: Implement Job State Storage

## Implementation Tasks

### 1. Update JobState Model

- [x] Update `app/models/state.py`:
  - Rename `timestamp` field to `updated_at`
  - Remove `download_url` field
  - Update docstring to reflect the new field name
  - Ensure field validation remains correct

### 2. Update EventProcessor

- [x] Update `_handle_started` method in `app/services/processor.py`:
  - Remove `download_url=None` parameter
  - Change `timestamp=event.timestamp` to `updated_at=event.timestamp`

- [x] Update `_handle_progress` method in `app/services/processor.py`:
  - Remove `download_url=None` parameter
  - Change `timestamp=event.timestamp` to `updated_at=event.timestamp`

- [x] Update `_handle_finished` method in `app/services/processor.py`:
  - Remove `download_url` variable extraction from payload
  - Remove `download_url=download_url` parameter
  - Change `timestamp=event.timestamp` to `updated_at=event.timestamp`

### 3. Update Tests

- [x] Update `tests/test_store.py`:
  - Replace all `timestamp=sample_timestamp` with `updated_at=sample_timestamp`
  - Remove all `download_url=None` parameters from `JobState` instantiations

- [x] Update `tests/test_processor.py`:
  - Replace all `state.timestamp` assertions with `state.updated_at`
  - Remove all `assert state.download_url is None` assertions
  - Remove all `download_url` parameters from `JobState` instantiations

### 4. Verify Implementation

- [x] Run all tests to ensure no regressions:
  - `uv run pytest tests/test_models.py`
  - `uv run pytest tests/test_store.py`
  - `uv run pytest tests/test_processor.py`
  - `uv run pytest tests/test_api.py`
  - `uv run pytest tests/test_websocket.py`

- [x] Verify code coverage remains at 80% or higher:
  - `uv run pytest --cov=app --cov-report=term-missing`

- [x] Run linting to ensure code style compliance:
  - `uv run ruff check app/ tests/`
  - `uv run ruff format --check app/ tests/`

### 5. Documentation

- [x] Update any inline docstrings that reference `timestamp` or `download_url`
- [x] Verify README.md does not reference the removed fields (if applicable)

## Order of Execution

1. Update JobState Model
2. Update EventProcessor
3. Update Tests
4. Verify Implementation
5. Documentation

## Summary

This change involves modifying the `JobState` model to align with the specified requirements by renaming `timestamp` to `updated_at` and removing the `download_url` field. The following files will be modified:

**Source Code:**
- `app/models/state.py` - Update model definition
- `app/services/processor.py` - Update three handler methods

**Tests:**
- `tests/test_store.py` - Update `JobState` instantiations
- `tests/test_processor.py` - Update assertions and instantiations

Total estimated tasks: 12

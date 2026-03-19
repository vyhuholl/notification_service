# Proposal: Implement Job State Storage

## Summary

Update the job state model to match the required specification by renaming the `timestamp` field to `updated_at` and removing the `download_url` field. The service will store the last state of each task in a Python `dict` with the following fields: `job_id`, `product`, `status`, `progress`, and `updated_at`.

## Problem

The current `JobState` model uses a `timestamp` field and includes a `download_url` field that are not aligned with the specified requirements. The state storage needs to be standardized to use `updated_at` for tracking when the state was last modified, and the `download_url` field is not needed in the core state model.

## Solution

Modify the `JobState` model in `app/models/state.py` to:

1. Rename `timestamp` field to `updated_at`
2. Remove the `download_url` field

The resulting model will have exactly the five required fields:
- `job_id`: Unique job identifier
- `product`: Product identifier (e.g., "import", "export")
- `status`: Current job status
- `progress`: Progress percentage (0-100), None if not applicable
- `updated_at`: ISO 8601 timestamp of the last state update

## Non-Goals

- Changing the storage mechanism (in-memory dict remains)
- Modifying the `JobStateStore` class interface
- Changing the event processing logic
- WebSocket implementation (separate concern)
- Database persistence (in-memory storage is acceptable for now)

## Success Criteria

- `JobState` model has exactly the five required fields
- `timestamp` is renamed to `updated_at`
- `download_url` field is removed
- All existing tests pass after the changes
- Code coverage remains at 80% or higher

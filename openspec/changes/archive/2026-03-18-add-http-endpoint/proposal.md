# Proposal: Add HTTP Events Endpoint

## Summary

Implement a `POST /events` HTTP endpoint that receives job state events from external services, validates them, stores the latest task state, and broadcasts updates to subscribed WebSocket clients.

## Problem

The notification service currently has no way to receive events from external services that perform long-running operations (import, export, report generation). These services need a way to notify the notification service about job state changes so that clients can receive real-time updates via WebSocket.

## Solution

Create a FastAPI endpoint at `POST /events` that:

1. Accepts JSON events with the following structure:
   - `type`: Event type (`job.started`, `job.progress`, `job.finished`)
   - `product`: Product identifier (e.g., "import", "export")
   - `job_id`: Unique job identifier (created by the calling service)
   - `timestamp`: ISO 8601 timestamp
   - `payload`: Event-specific data

2. Validates required fields:
   - All top-level fields must be present
   - `type` must be one of the supported event types
   - `timestamp` must be a valid ISO 8601 datetime
   - `job_id` must be a non-empty string

3. Processes the event based on type:
   - `job.started`: Initialize job state
   - `job.progress`: Update job progress
   - `job.finished`: Mark job as complete with final status

4. Stores the latest state for each `job_id`

5. Broadcasts the event to all WebSocket clients subscribed to that `job_id`

6. Returns HTTP 200 on success

## Non-Goals

- WebSocket implementation (separate change)
- Event persistence to database (in-memory storage is acceptable for now)
- Authentication/authorization on the endpoint
- Event replay or history tracking
- Batch event processing

## Success Criteria

- Endpoint accepts valid events and returns 200
- Invalid events are rejected with appropriate error responses
- Latest state is stored per job_id
- WebSocket clients receive updates (when WebSocket is implemented)
- Tests cover happy path and error cases

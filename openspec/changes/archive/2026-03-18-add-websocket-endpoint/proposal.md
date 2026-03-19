# Proposal: Add WebSocket Endpoint

## Summary

Implement a `GET /ws` WebSocket endpoint that allows clients to subscribe to real-time job state updates. Clients send subscription messages with a job_id, and the server maintains connections and broadcasts events to subscribed clients.

## Problem

The notification service currently has an HTTP endpoint for receiving events and a placeholder WebSocket manager, but clients have no way to receive real-time updates. External services performing long-running operations (import, export, report generation) need to notify clients about job state changes in real-time.

## Solution

Create a WebSocket endpoint at `GET /ws` that:

1. Accepts WebSocket connections from clients
2. Receives subscription messages with the following structure:
   ```json
   {
     "action": "subscribe",
     "job_id": "123"
   }
   ```
3. Subscribes the client to updates for the specified `job_id`
4. Sends the current job state (if available) immediately after subscription
5. Broadcasts new events to all clients subscribed to that `job_id` when events arrive via the HTTP endpoint
6. Handles connection lifecycle (connect, disconnect, error)

## Non-Goals

- Authentication/authorization on the WebSocket endpoint
- Connection persistence across server restarts
- Message queuing for disconnected clients
- Support for multiple subscriptions per connection
- Unsubscribe functionality (connections can simply close)

## Success Criteria

- WebSocket endpoint accepts connections
- Clients can subscribe to job updates by sending subscribe messages
- Current job state is sent immediately after subscription (if available)
- New events are broadcast to all subscribed clients
- Connections are properly cleaned up when clients disconnect
- Tests cover happy path and error cases

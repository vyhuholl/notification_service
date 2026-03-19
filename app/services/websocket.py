"""WebSocket manager for broadcasting events to clients."""

import logging

from fastapi import WebSocket

from app.models.events import EventBase
from app.models.state import JobState

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manager for WebSocket connections and event broadcasting.

    This class manages WebSocket client connections, allowing clients to
    subscribe to specific job IDs and receive real-time event broadcasts.

    Attributes:
        _connections: Dictionary mapping job_id to set of WebSocket connections.
        _job_mapping: Dictionary mapping WebSocket connection to subscribed job_id.
    """

    def __init__(self) -> None:
        """Initialize the WebSocket manager."""
        self._connections: dict[str, set[WebSocket]] = {}
        self._job_mapping: dict[WebSocket, str] = {}

    async def subscribe(self, job_id: str, websocket: WebSocket) -> None:
        """Subscribe a WebSocket connection to a job.

        Adds the connection to the job's subscriber set and stores the
        reverse mapping for cleanup on disconnect.

        Args:
            job_id: The job identifier to subscribe to.
            websocket: The WebSocket connection to subscribe.
        """
        if job_id not in self._connections:
            self._connections[job_id] = set()
        self._connections[job_id].add(websocket)
        self._job_mapping[websocket] = job_id
        logger.info(f"Subscribed connection to job_id: {job_id}")

    async def unsubscribe(self, websocket: WebSocket) -> None:
        """Remove a connection from all subscriptions.

        Removes the connection from the job's subscriber set and cleans up
        the reverse mapping. This is called when a client disconnects.

        Args:
            websocket: The WebSocket connection to unsubscribe.
        """
        job_id = self._job_mapping.get(websocket)
        if job_id and job_id in self._connections:
            self._connections[job_id].discard(websocket)
            # Clean up empty connection sets
            if not self._connections[job_id]:
                del self._connections[job_id]
        self._job_mapping.pop(websocket, None)
        logger.info(f"Unsubscribed connection from job_id: {job_id}")

    async def broadcast(self, job_id: str, event: EventBase) -> None:
        """Broadcast an event to all subscribers of a job.

        Sends the event to all WebSocket connections subscribed to the
        specified job_id. Failed connections are removed from subscribers.

        Args:
            job_id: The job identifier to broadcast to.
            event: The event to broadcast.
        """
        if job_id not in self._connections:
            logger.debug(f"No subscribers for job_id: {job_id}")
            return

        # Create a copy to avoid modifying the set while iterating
        connections = self._connections[job_id].copy()
        failed_connections: set[WebSocket] = set()

        for websocket in connections:
            try:
                await websocket.send_json(event.model_dump(mode="json"))
            except Exception as e:
                logger.warning(
                    f"Failed to send event to connection for job_id {job_id}: {e}"
                )
                failed_connections.add(websocket)

        # Remove failed connections
        for websocket in failed_connections:
            await self.unsubscribe(websocket)

        logger.info(
            f"Broadcasted event to {len(connections) - len(failed_connections)} "
            f"subscribers for job_id: {job_id}"
        )

    async def send_state(self, websocket: WebSocket, state: JobState) -> None:
        """Send a job state to a specific connection.

        Args:
            websocket: The WebSocket connection to send the state to.
            state: The job state to send.

        Raises:
            RuntimeError: If sending the state fails.
        """
        try:
            await websocket.send_json(state.model_dump(mode="json"))
            logger.info(f"Sent state for job_id: {state.job_id}")
        except Exception as e:
            logger.error(f"Failed to send state: {e}")
            raise RuntimeError(f"Failed to send state: {e}") from e

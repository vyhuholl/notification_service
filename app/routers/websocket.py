"""WebSocket router for real-time job updates."""

import logging

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.models.websocket import SubscribeMessage
from app.services.store import JobStateStore
from app.services.websocket import WebSocketManager

logger = logging.getLogger(__name__)

# Global instances for dependency injection
_ws_manager = WebSocketManager()


router = APIRouter(prefix="/ws", tags=["websocket"])


async def get_ws_manager() -> WebSocketManager:
    """Dependency injection for WebSocketManager.

    Returns:
        The shared WebSocketManager instance.
    """
    return _ws_manager


async def get_store() -> JobStateStore:
    """Dependency injection for JobStateStore.

    Returns:
        The shared JobStateStore instance.
    """
    # Import here to avoid circular import
    from app.routers.events import _store

    return _store


async def handle_subscribe_message(
    message: dict,
    websocket: WebSocket,
    ws_manager: WebSocketManager,
) -> str:
    """Handle a subscribe message from client.

    Parses and validates the subscribe message, ensuring it has
    the correct structure and required fields.

    Args:
        message: The raw message dictionary from the client.
        websocket: The WebSocket connection to subscribe.
        ws_manager: The WebSocketManager instance.

    Returns:
        The job_id from the validated subscribe message.

    Raises:
        ValueError: If the message is invalid or missing required fields.
    """
    try:
        subscribe_msg = SubscribeMessage(**message)
        await ws_manager.subscribe(subscribe_msg.job_id, websocket)
        return subscribe_msg.job_id
    except ValidationError as e:
        raise ValueError(f"Invalid subscribe message: {e}") from e


@router.websocket("")
async def websocket_endpoint(
    websocket: WebSocket,
    ws_manager: WebSocketManager = Depends(get_ws_manager),
    store: JobStateStore = Depends(get_store),
) -> None:
    """WebSocket endpoint for real-time job updates.

    This endpoint accepts WebSocket connections from clients and allows
    them to subscribe to real-time updates for specific jobs.

    The client must send a subscribe message in the following format:
    {
        "action": "subscribe",
        "job_id": "job-123"
    }

    After successful subscription, the client will receive:
    1. The current job state (if available)
    2. All subsequent events for that job

    Args:
        websocket: The WebSocket connection.
        ws_manager: The WebSocketManager instance (injected).
        store: The JobStateStore instance (injected).
    """
    await websocket.accept()
    logger.info("WebSocket connection accepted")

    try:
        # Wait for subscribe message from client
        message = await websocket.receive_json()
        logger.debug(f"Received message: {message}")

        # Handle subscription
        job_id = await handle_subscribe_message(message, websocket, ws_manager)

        # Send current state if available
        current_state = store.get(job_id)
        if current_state:
            await ws_manager.send_state(websocket, current_state)
            logger.info(f"Sent current state for job_id: {job_id}")

        # Keep connection alive and handle incoming messages
        while True:
            # Receive and handle any additional messages
            # Currently, we only expect the initial subscribe message
            # Additional messages can be handled here in the future
            await websocket.receive_json()

    except ValueError as e:
        # Invalid subscribe message
        logger.warning(f"Invalid subscribe message: {e}")
        await websocket.close(code=1008, reason=str(e))
    except WebSocketDisconnect:
        # Client disconnected normally
        logger.info("WebSocket client disconnected")
    except Exception as e:
        # Unexpected error
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1011, reason="Internal server error")
    finally:
        # Cleanup on disconnect
        await ws_manager.unsubscribe(websocket)

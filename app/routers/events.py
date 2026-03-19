"""Events router for handling job state events."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.events import EventBase
from app.services.processor import EventProcessor
from app.services.store import JobStateStore
from app.services.websocket import WebSocketManager

# Global instances for dependency injection
_store = JobStateStore()
_processor = EventProcessor(_store)
_ws_manager = WebSocketManager()


router = APIRouter(prefix="/events", tags=["events"])


async def get_store() -> JobStateStore:
    """Dependency injection for JobStateStore.

    Returns:
        The shared JobStateStore instance.
    """
    return _store


async def get_processor() -> EventProcessor:
    """Dependency injection for EventProcessor.

    Returns:
        The shared EventProcessor instance.
    """
    return _processor


async def get_ws_manager() -> WebSocketManager:
    """Dependency injection for WebSocketManager.

    Returns:
        The shared WebSocketManager instance.
    """
    return _ws_manager


@router.post(
    "",
    status_code=status.HTTP_200_OK,
    summary="Submit a job state event",
    description=(
        "Accepts job state events from external services, validates them, "
        "stores the latest state, and broadcasts updates to WebSocket clients."
    ),
    responses={
        200: {"description": "Event accepted and processed"},
        400: {"description": "Validation error"},
        422: {"description": "Malformed JSON"},
        500: {"description": "Internal server error"},
    },
)
async def create_event(
    event: EventBase,
    processor: Annotated[EventProcessor, Depends(get_processor)] = None,  # type: ignore[assignment]
    ws_manager: Annotated[WebSocketManager, Depends(get_ws_manager)] = None,  # type: ignore[assignment]
) -> dict:
    """Process a job state event.

    This endpoint receives job state events from external services,
    validates them using Pydantic models, processes the event to update
    the job state, and broadcasts the event to subscribed WebSocket clients.

    Args:
        event: The job state event to process.
        processor: The EventProcessor service (injected).
        ws_manager: The WebSocketManager service (injected).

    Returns:
        A dictionary with status and job_id.

    Raises:
        HTTPException: If event processing fails.
    """
    try:
        processor.process_event(event)
        await ws_manager.broadcast(event.job_id, event)
        return {"status": "accepted", "job_id": event.job_id}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        ) from e

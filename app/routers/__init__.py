"""API routers for the notification service."""

from app.routers.events import router as events_router
from app.routers.websocket import router as websocket_router

__all__ = ["events_router", "websocket_router"]

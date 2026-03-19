"""Main FastAPI application for the notification service."""

from fastapi import FastAPI

from app.routers import events_router, websocket_router

app = FastAPI(
    title="Notification Service",
    description="Service for receiving and broadcasting job state events",
    version="0.1.0",
)

app.include_router(events_router)
app.include_router(websocket_router)


@app.get("/", tags=["health"])
async def root() -> dict:
    """Health check endpoint.

    Returns:
        A dictionary with a welcome message.
    """
    return {"message": "Notification Service API"}

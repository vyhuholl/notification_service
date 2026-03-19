"""WebSocket message models for client-server communication."""

from typing import Literal

from pydantic import BaseModel, Field

from app.models.events import EventBase
from app.models.state import JobState


class SubscribeMessage(BaseModel):
    """Message from client to subscribe to job updates.

    This model represents a subscription request sent by a WebSocket client
    to receive real-time updates for a specific job.

    Attributes:
        action: The action type, must be "subscribe".
        job_id: The unique identifier of the job to subscribe to.
    """

    action: Literal["subscribe"] = Field(
        default="subscribe",
        description="The action to perform, must be 'subscribe'",
    )
    job_id: str = Field(
        ..., min_length=1, description="The job ID to subscribe to"
    )


# Union type for all WebSocket message types
WSMessage = SubscribeMessage | EventBase | JobState

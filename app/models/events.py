"""Event models for job state notifications."""

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class EventType(str, Enum):
    """Enumeration of supported event types."""

    JOB_STARTED = "job.started"
    JOB_PROGRESS = "job.progress"
    JOB_FINISHED = "job.finished"


class JobStatus(str, Enum):
    """Enumeration of job statuses."""

    STARTED = "started"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class EventBase(BaseModel):
    """Base model for all job state events.

    Attributes:
        type: The type of event (job.started, job.progress, job.finished).
        product: Product identifier (e.g., "import", "export").
        job_id: Unique job identifier created by the calling service.
        timestamp: ISO 8601 timestamp of when the event occurred.
        payload: Event-specific data.
    """

    type: EventType
    product: str = Field(..., min_length=1)
    job_id: str = Field(..., min_length=1)
    timestamp: datetime
    payload: dict

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime) -> datetime:
        """Validate that timestamp is not in the future.

        Args:
            value: The timestamp to validate.

        Returns:
            The validated timestamp.

        Raises:
            ValueError: If timestamp is in the future.
        """
        if value > datetime.now(value.tzinfo):
            raise ValueError("Timestamp cannot be in the future")
        return value


class JobStartedEvent(BaseModel):
    """Event payload for job.started events.

    Attributes:
        status: The initial job status (must be "started").
    """

    status: Literal["started"]


class JobProgressEvent(BaseModel):
    """Event payload for job.progress events.

    Attributes:
        status: The current job status (must be "running").
        progress: Progress percentage (0-100).
    """

    status: Literal["running"]
    progress: int = Field(..., ge=0, le=100)


class JobFinishedEvent(BaseModel):
    """Event payload for job.finished events.

    Attributes:
        status: The final job status ("success" or "failed").
        download_url: Optional URL to download the result (for successful jobs).
    """

    status: Literal["success", "failed"]
    download_url: str | None = None

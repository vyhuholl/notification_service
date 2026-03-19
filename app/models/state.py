"""Job state model for tracking latest job information."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.events import JobStatus


class JobState(BaseModel):
    """Model representing the latest state of a job.

    Attributes:
        job_id: Unique job identifier.
        product: Product identifier (e.g., "import", "export").
        status: Current job status.
        progress: Progress percentage (0-100), None if not applicable.
        updated_at: ISO 8601 timestamp of the last state update.
    """

    job_id: str = Field(..., min_length=1)
    product: str = Field(..., min_length=1)
    status: JobStatus
    progress: int | None = Field(None, ge=0, le=100)
    updated_at: datetime

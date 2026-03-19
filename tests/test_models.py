"""Tests for data models."""

from datetime import datetime, timezone, timedelta

import pytest
from pydantic import ValidationError

from app.models.events import (
    EventBase,
    EventType,
    JobFinishedEvent,
    JobProgressEvent,
    JobStartedEvent,
    JobStatus,
)


class TestEventType:
    """Tests for EventType enum."""

    def test_event_type_values(self) -> None:
        """Test that EventType has correct values."""
        assert EventType.JOB_STARTED == "job.started"
        assert EventType.JOB_PROGRESS == "job.progress"
        assert EventType.JOB_FINISHED == "job.finished"


class TestJobStatus:
    """Tests for JobStatus enum."""

    def test_job_status_values(self) -> None:
        """Test that JobStatus has correct values."""
        assert JobStatus.STARTED == "started"
        assert JobStatus.RUNNING == "running"
        assert JobStatus.SUCCESS == "success"
        assert JobStatus.FAILED == "failed"


class TestEventBase:
    """Tests for EventBase model."""

    def test_valid_event(self, sample_timestamp: datetime) -> None:
        """Test creating a valid event."""
        event = EventBase(
            type=EventType.JOB_STARTED,
            product="import",
            job_id="job-123",
            timestamp=sample_timestamp,
            payload={"status": "started"},
        )
        assert event.type == EventType.JOB_STARTED
        assert event.product == "import"
        assert event.job_id == "job-123"
        assert event.timestamp == sample_timestamp
        assert event.payload == {"status": "started"}

    def test_missing_required_fields(self) -> None:
        """Test that missing required fields raise ValidationError."""
        with pytest.raises(ValidationError):
            EventBase(
                type=EventType.JOB_STARTED,
                product="import",
                # Missing job_id, timestamp, payload
            )

    def test_empty_product(self, sample_timestamp: datetime) -> None:
        """Test that empty product raises ValidationError."""
        with pytest.raises(ValidationError):
            EventBase(
                type=EventType.JOB_STARTED,
                product="",
                job_id="job-123",
                timestamp=sample_timestamp,
                payload={"status": "started"},
            )

    def test_empty_job_id(self, sample_timestamp: datetime) -> None:
        """Test that empty job_id raises ValidationError."""
        with pytest.raises(ValidationError):
            EventBase(
                type=EventType.JOB_STARTED,
                product="import",
                job_id="",
                timestamp=sample_timestamp,
                payload={"status": "started"},
            )

    def test_future_timestamp(self, sample_timestamp: datetime) -> None:
        """Test that future timestamp raises ValidationError."""
        future_time = datetime.now(timezone.utc) + timedelta(days=1)
        with pytest.raises(ValidationError):
            EventBase(
                type=EventType.JOB_STARTED,
                product="import",
                job_id="job-123",
                timestamp=future_time,
                payload={"status": "started"},
            )


class TestJobStartedEvent:
    """Tests for JobStartedEvent model."""

    def test_valid_started_event(self) -> None:
        """Test creating a valid job.started event."""
        event = JobStartedEvent(status="started")
        assert event.status == "started"

    def test_invalid_status(self) -> None:
        """Test that invalid status raises ValidationError."""
        with pytest.raises(ValidationError):
            JobStartedEvent(status="running")


class TestJobProgressEvent:
    """Tests for JobProgressEvent model."""

    def test_valid_progress_event(self) -> None:
        """Test creating a valid job.progress event."""
        event = JobProgressEvent(status="running", progress=50)
        assert event.status == "running"
        assert event.progress == 50

    def test_progress_out_of_range_high(self) -> None:
        """Test that progress > 100 raises ValidationError."""
        with pytest.raises(ValidationError):
            JobProgressEvent(status="running", progress=101)

    def test_progress_out_of_range_low(self) -> None:
        """Test that progress < 0 raises ValidationError."""
        with pytest.raises(ValidationError):
            JobProgressEvent(status="running", progress=-1)

    def test_progress_at_boundaries(self) -> None:
        """Test that progress at boundaries (0 and 100) is valid."""
        event_low = JobProgressEvent(status="running", progress=0)
        assert event_low.progress == 0

        event_high = JobProgressEvent(status="running", progress=100)
        assert event_high.progress == 100


class TestJobFinishedEvent:
    """Tests for JobFinishedEvent model."""

    def test_valid_finished_success(self) -> None:
        """Test creating a valid job.finished event with success."""
        event = JobFinishedEvent(
            status="success", download_url="https://example.com/file"
        )
        assert event.status == "success"
        assert event.download_url == "https://example.com/file"

    def test_valid_finished_failed(self) -> None:
        """Test creating a valid job.finished event with failed."""
        event = JobFinishedEvent(status="failed")
        assert event.status == "failed"
        assert event.download_url is None

    def test_invalid_status(self) -> None:
        """Test that invalid status raises ValidationError."""
        with pytest.raises(ValidationError):
            JobFinishedEvent(status="running")

    def test_optional_download_url(self) -> None:
        """Test that download_url is optional."""
        event = JobFinishedEvent(status="success")
        assert event.download_url is None

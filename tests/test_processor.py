"""Tests for EventProcessor."""

import pytest

from app.models.events import EventBase, EventType
from app.models.state import JobStatus
from app.services.processor import EventProcessor
from app.services.store import JobStateStore


class TestEventProcessor:
    """Tests for EventProcessor class."""

    def test_process_started_event(
        self, job_started_event: dict, sample_timestamp
    ) -> None:
        """Test processing a job.started event."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(**job_started_event)
        state = processor.process_event(event)

        assert state.job_id == "job-123"
        assert state.product == "import"
        assert state.status == JobStatus.STARTED
        assert state.progress == 0
        assert state.updated_at == sample_timestamp

        # Verify state is stored
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.STARTED

    def test_process_progress_event(
        self, job_progress_event: dict, sample_timestamp
    ) -> None:
        """Test processing a job.progress event."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(**job_progress_event)
        state = processor.process_event(event)

        assert state.job_id == "job-123"
        assert state.product == "import"
        assert state.status == JobStatus.RUNNING
        assert state.progress == 50
        assert state.updated_at == sample_timestamp

        # Verify state is stored
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.RUNNING
        assert retrieved.progress == 50

    def test_process_finished_success(
        self, job_finished_success_event: dict, sample_timestamp
    ) -> None:
        """Test processing a successful job.finished event."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(**job_finished_success_event)
        state = processor.process_event(event)

        assert state.job_id == "job-123"
        assert state.product == "import"
        assert state.status == JobStatus.SUCCESS
        assert state.progress is None
        assert state.updated_at == sample_timestamp

        # Verify state is stored
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.SUCCESS

    def test_process_finished_failed(
        self, job_finished_failed_event: dict, sample_timestamp
    ) -> None:
        """Test processing a failed job.finished event."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(**job_finished_failed_event)
        state = processor.process_event(event)

        assert state.job_id == "job-123"
        assert state.product == "import"
        assert state.status == JobStatus.FAILED
        assert state.progress is None
        assert state.updated_at == sample_timestamp

        # Verify state is stored
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.FAILED

    def test_progress_without_progress_value(self, sample_timestamp) -> None:
        """Test that job.progress without progress value raises ValueError."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(
            type=EventType.JOB_PROGRESS,
            product="import",
            job_id="job-123",
            timestamp=sample_timestamp,
            payload={"status": "running"},  # Missing progress
        )

        with pytest.raises(ValueError, match="Progress value is required"):
            processor.process_event(event)

    def test_finished_without_status(self, sample_timestamp) -> None:
        """Test that job.finished without status raises ValueError."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(
            type=EventType.JOB_FINISHED,
            product="import",
            job_id="job-123",
            timestamp=sample_timestamp,
            payload={},  # Missing status
        )

        with pytest.raises(ValueError, match="Status value is required"):
            processor.process_event(event)

    def test_finished_with_invalid_status(self, sample_timestamp) -> None:
        """Test that job.finished with invalid status raises ValueError."""
        store = JobStateStore()
        processor = EventProcessor(store)

        event = EventBase(
            type=EventType.JOB_FINISHED,
            product="import",
            job_id="job-123",
            timestamp=sample_timestamp,
            payload={"status": "invalid"},
        )

        with pytest.raises(ValueError, match="Invalid status value"):
            processor.process_event(event)

    def test_unknown_event_type(self, sample_timestamp) -> None:
        """Test that unknown event type is caught by Pydantic validation.

        Note: Invalid event types are caught by Pydantic's enum validation
        before they reach the processor, so this test verifies that behavior.
        """
        store = JobStateStore()
        EventProcessor(store)

        # Invalid event types are caught by Pydantic's enum validation
        # before they reach the processor
        from pydantic import ValidationError

        with pytest.raises(ValidationError, match="Input should be"):
            EventBase(
                type="unknown.type",  # type: ignore[arg-type]
                product="import",
                job_id="job-123",
                timestamp=sample_timestamp,
                payload={},
            )

    def test_state_updates_overwrite_previous(
        self, job_started_event: dict, job_progress_event: dict
    ) -> None:
        """Test that processing multiple events overwrites previous state."""
        store = JobStateStore()
        processor = EventProcessor(store)

        # Process started event
        started_event = EventBase(**job_started_event)
        processor.process_event(started_event)

        # Process progress event
        progress_event = EventBase(**job_progress_event)
        processor.process_event(progress_event)

        # Verify final state
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.RUNNING
        assert retrieved.progress == 50

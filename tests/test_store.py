"""Tests for JobStateStore."""

from datetime import datetime


from app.models.state import JobState
from app.models.events import JobStatus
from app.services.store import JobStateStore


class TestJobStateStore:
    """Tests for JobStateStore class."""

    def test_initial_state(self) -> None:
        """Test that store is initialized empty."""
        store = JobStateStore()
        assert store.list_all() == []

    def test_set_and_get(self, sample_timestamp: datetime) -> None:
        """Test setting and getting a job state."""
        store = JobStateStore()
        state = JobState(
            job_id="job-123",
            product="import",
            status=JobStatus.STARTED,
            progress=0,
            updated_at=sample_timestamp,
        )
        store.set("job-123", state)
        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.job_id == "job-123"
        assert retrieved.status == JobStatus.STARTED

    def test_get_nonexistent(self) -> None:
        """Test getting a non-existent job returns None."""
        store = JobStateStore()
        assert store.get("nonexistent") is None

    def test_delete_existing(self, sample_timestamp: datetime) -> None:
        """Test deleting an existing job state."""
        store = JobStateStore()
        state = JobState(
            job_id="job-123",
            product="import",
            status=JobStatus.STARTED,
            progress=0,
            updated_at=sample_timestamp,
        )
        store.set("job-123", state)
        assert store.get("job-123") is not None
        store.delete("job-123")
        assert store.get("job-123") is None

    def test_delete_nonexistent(self) -> None:
        """Test deleting a non-existent job does not raise error."""
        store = JobStateStore()
        store.delete("nonexistent")  # Should not raise

    def test_update_existing(self, sample_timestamp: datetime) -> None:
        """Test updating an existing job state."""
        store = JobStateStore()
        state1 = JobState(
            job_id="job-123",
            product="import",
            status=JobStatus.STARTED,
            progress=0,
            updated_at=sample_timestamp,
        )
        store.set("job-123", state1)

        state2 = JobState(
            job_id="job-123",
            product="import",
            status=JobStatus.RUNNING,
            progress=50,
            updated_at=sample_timestamp,
        )
        store.set("job-123", state2)

        retrieved = store.get("job-123")
        assert retrieved is not None
        assert retrieved.status == JobStatus.RUNNING
        assert retrieved.progress == 50

    def test_list_all(self, sample_timestamp: datetime) -> None:
        """Test listing all job states."""
        store = JobStateStore()
        state1 = JobState(
            job_id="job-1",
            product="import",
            status=JobStatus.STARTED,
            progress=0,
            updated_at=sample_timestamp,
        )
        state2 = JobState(
            job_id="job-2",
            product="export",
            status=JobStatus.RUNNING,
            progress=50,
            updated_at=sample_timestamp,
        )
        store.set("job-1", state1)
        store.set("job-2", state2)

        all_states = store.list_all()
        assert len(all_states) == 2
        job_ids = {s.job_id for s in all_states}
        assert job_ids == {"job-1", "job-2"}

    def test_clear(self, sample_timestamp: datetime) -> None:
        """Test clearing all job states."""
        store = JobStateStore()
        state = JobState(
            job_id="job-123",
            product="import",
            status=JobStatus.STARTED,
            progress=0,
            updated_at=sample_timestamp,
        )
        store.set("job-123", state)
        assert len(store.list_all()) == 1

        store.clear()
        assert len(store.list_all()) == 0

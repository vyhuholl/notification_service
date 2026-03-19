"""In-memory storage for job states."""

from app.models.state import JobState


class JobStateStore:
    """In-memory storage for latest job states.

    This class provides a simple dictionary-based storage mechanism for
    tracking the latest state of jobs. Thread safety is not required for
    the initial implementation as FastAPI runs in a single-threaded mode
    for the MVP.

    Attributes:
        _states: Dictionary mapping job_id to JobState objects.
    """

    def __init__(self) -> None:
        """Initialize the job state store with an empty dictionary."""
        self._states: dict[str, JobState] = {}

    def get(self, job_id: str) -> JobState | None:
        """Retrieve the state for a given job.

        Args:
            job_id: The unique job identifier.

        Returns:
            The JobState if found, None otherwise.
        """
        return self._states.get(job_id)

    def set(self, job_id: str, state: JobState) -> None:
        """Store or update the state for a given job.

        Args:
            job_id: The unique job identifier.
            state: The JobState to store.
        """
        self._states[job_id] = state

    def delete(self, job_id: str) -> None:
        """Remove the state for a given job.

        Args:
            job_id: The unique job identifier.
        """
        self._states.pop(job_id, None)

    def clear(self) -> None:
        """Clear all stored job states."""
        self._states.clear()

    def list_all(self) -> list[JobState]:
        """Get all stored job states.

        Returns:
            A list of all JobState objects.
        """
        return list(self._states.values())

"""Event processor for handling job state events."""

from app.models.events import EventBase, EventType, JobStatus
from app.models.state import JobState
from app.services.store import JobStateStore


class EventProcessor:
    """Processes job state events and updates job state accordingly.

    This class handles the logic for processing different event types
    and updating the job state in the store.

    Attributes:
        _store: The JobStateStore for persisting job states.
    """

    def __init__(self, store: JobStateStore) -> None:
        """Initialize the event processor with a state store.

        Args:
            store: The JobStateStore instance to use for persistence.
        """
        self._store = store

    def process_event(self, event: EventBase) -> JobState:
        """Process a job state event and return the updated job state.

        Args:
            event: The event to process.

        Returns:
            The updated JobState.

        Raises:
            ValueError: If the event type is unknown.
        """
        match event.type:
            case EventType.JOB_STARTED:
                return self._handle_started(event)
            case EventType.JOB_PROGRESS:
                return self._handle_progress(event)
            case EventType.JOB_FINISHED:
                return self._handle_finished(event)
            case _:
                raise ValueError(f"Unknown event type: {event.type}")

    def _handle_started(self, event: EventBase) -> JobState:
        """Handle a job.started event.

        Args:
            event: The job.started event.

        Returns:
            The newly created JobState.
        """
        state = JobState(
            job_id=event.job_id,
            product=event.product,
            status=JobStatus.STARTED,
            progress=0,
            updated_at=event.timestamp,
        )
        self._store.set(event.job_id, state)
        return state

    def _handle_progress(self, event: EventBase) -> JobState:
        """Handle a job.progress event.

        Args:
            event: The job.progress event.

        Returns:
            The updated JobState.

        Raises:
            ValueError: If progress value is missing from payload.
        """
        progress = event.payload.get("progress")
        if progress is None:
            raise ValueError(
                "Progress value is required for job.progress event"
            )

        state = JobState(
            job_id=event.job_id,
            product=event.product,
            status=JobStatus.RUNNING,
            progress=progress,
            updated_at=event.timestamp,
        )
        self._store.set(event.job_id, state)
        return state

    def _handle_finished(self, event: EventBase) -> JobState:
        """Handle a job.finished event.

        Args:
            event: The job.finished event.

        Returns:
            The updated JobState.

        Raises:
            ValueError: If status is missing from payload.
        """
        status_str = event.payload.get("status")
        if status_str is None:
            raise ValueError("Status value is required for job.finished event")

        try:
            status = JobStatus(status_str)
        except ValueError as e:
            raise ValueError(f"Invalid status value: {status_str}") from e

        state = JobState(
            job_id=event.job_id,
            product=event.product,
            status=status,
            progress=None,
            updated_at=event.timestamp,
        )
        self._store.set(event.job_id, state)
        return state

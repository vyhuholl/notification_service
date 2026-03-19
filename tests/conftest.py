"""Pytest fixtures for testing."""

from datetime import datetime, timezone

import pytest


@pytest.fixture
def sample_timestamp() -> datetime:
    """Return a sample timestamp for testing.

    Returns:
        A datetime object in UTC timezone.
    """
    return datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def job_started_event(sample_timestamp: datetime) -> dict:
    """Return a sample job.started event.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        A dictionary representing a job.started event.
    """
    return {
        "type": "job.started",
        "product": "import",
        "job_id": "job-123",
        "timestamp": sample_timestamp,
        "payload": {"status": "started"},
    }


@pytest.fixture
def job_progress_event(sample_timestamp: datetime) -> dict:
    """Return a sample job.progress event.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        A dictionary representing a job.progress event.
    """
    return {
        "type": "job.progress",
        "product": "import",
        "job_id": "job-123",
        "timestamp": sample_timestamp,
        "payload": {"status": "running", "progress": 50},
    }


@pytest.fixture
def job_finished_success_event(sample_timestamp: datetime) -> dict:
    """Return a sample job.finished event with success status.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        A dictionary representing a successful job.finished event.
    """
    return {
        "type": "job.finished",
        "product": "import",
        "job_id": "job-123",
        "timestamp": sample_timestamp,
        "payload": {
            "status": "success",
            "download_url": "https://example.com/file",
        },
    }


@pytest.fixture
def job_finished_failed_event(sample_timestamp: datetime) -> dict:
    """Return a sample job.finished event with failed status.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        A dictionary representing a failed job.finished event.
    """
    return {
        "type": "job.finished",
        "product": "import",
        "job_id": "job-123",
        "timestamp": sample_timestamp,
        "payload": {"status": "failed"},
    }

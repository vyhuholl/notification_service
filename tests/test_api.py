"""Tests for HTTP API endpoints."""

from datetime import datetime, timezone, timedelta

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class TestEventsEndpoint:
    """Tests for POST /events endpoint."""

    def test_post_started_event(self, sample_timestamp: datetime) -> None:
        """Test posting a job.started event."""
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "accepted"
        assert data["job_id"] == "job-123"

    def test_post_progress_event(self, sample_timestamp: datetime) -> None:
        """Test posting a job.progress event."""
        response = client.post(
            "/events",
            json={
                "type": "job.progress",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "running", "progress": 50},
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "accepted"
        assert data["job_id"] == "job-123"

    def test_post_finished_success_event(
        self, sample_timestamp: datetime
    ) -> None:
        """Test posting a successful job.finished event."""
        response = client.post(
            "/events",
            json={
                "type": "job.finished",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {
                    "status": "success",
                    "download_url": "https://example.com/file",
                },
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "accepted"
        assert data["job_id"] == "job-123"

    def test_post_finished_failed_event(
        self, sample_timestamp: datetime
    ) -> None:
        """Test posting a failed job.finished event."""
        response = client.post(
            "/events",
            json={
                "type": "job.finished",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "failed"},
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "accepted"
        assert data["job_id"] == "job-123"

    def test_missing_required_fields(self) -> None:
        """Test that missing required fields returns 422."""
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                # Missing product, job_id, timestamp, payload
            },
        )
        assert response.status_code == 422

    def test_empty_product(self, sample_timestamp: datetime) -> None:
        """Test that empty product returns 422."""
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 422

    def test_empty_job_id(self, sample_timestamp: datetime) -> None:
        """Test that empty job_id returns 422."""
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "import",
                "job_id": "",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 422

    def test_invalid_event_type(self, sample_timestamp: datetime) -> None:
        """Test that invalid event type returns 422."""
        response = client.post(
            "/events",
            json={
                "type": "invalid.type",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 422

    def test_progress_without_progress_value(
        self, sample_timestamp: datetime
    ) -> None:
        """Test that job.progress without progress returns 400."""
        response = client.post(
            "/events",
            json={
                "type": "job.progress",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "running"},  # Missing progress
            },
        )
        assert response.status_code == 400
        assert "Progress value is required" in response.json()["detail"]

    def test_finished_without_status(self, sample_timestamp: datetime) -> None:
        """Test that job.finished without status returns 400."""
        response = client.post(
            "/events",
            json={
                "type": "job.finished",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {},  # Missing status
            },
        )
        assert response.status_code == 400
        assert "Status value is required" in response.json()["detail"]

    def test_finished_with_invalid_status(
        self, sample_timestamp: datetime
    ) -> None:
        """Test that job.finished with invalid status returns 400."""
        response = client.post(
            "/events",
            json={
                "type": "job.finished",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "invalid"},
            },
        )
        assert response.status_code == 400
        assert "Invalid status value" in response.json()["detail"]

    def test_progress_out_of_range_high(
        self, sample_timestamp: datetime
    ) -> None:
        """Test that progress > 100 returns 400.

        Note: Progress validation happens in the processor, not in Pydantic,
        so this returns a 400 business logic error rather than 422.
        """
        response = client.post(
            "/events",
            json={
                "type": "job.progress",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "running", "progress": 101},
            },
        )
        assert response.status_code == 400

    def test_progress_out_of_range_low(
        self, sample_timestamp: datetime
    ) -> None:
        """Test that progress < 0 returns 400.

        Note: Progress validation happens in the processor, not in Pydantic,
        so this returns a 400 business logic error rather than 422.
        """
        response = client.post(
            "/events",
            json={
                "type": "job.progress",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "running", "progress": -1},
            },
        )
        assert response.status_code == 400

    def test_invalid_timestamp_format(self) -> None:
        """Test that invalid timestamp format returns 422."""
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "import",
                "job_id": "job-123",
                "timestamp": "not-a-timestamp",
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 422

    def test_future_timestamp(self) -> None:
        """Test that future timestamp returns 422."""
        future_time = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "import",
                "job_id": "job-123",
                "timestamp": future_time.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response.status_code == 422

    def test_multiple_events_same_job(
        self, sample_timestamp: datetime
    ) -> None:
        """Test posting multiple events for the same job."""
        # Post started event
        response1 = client.post(
            "/events",
            json={
                "type": "job.started",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "started"},
            },
        )
        assert response1.status_code == 200

        # Post progress event
        response2 = client.post(
            "/events",
            json={
                "type": "job.progress",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "running", "progress": 50},
            },
        )
        assert response2.status_code == 200

        # Post finished event
        response3 = client.post(
            "/events",
            json={
                "type": "job.finished",
                "product": "import",
                "job_id": "job-123",
                "timestamp": sample_timestamp.isoformat(),
                "payload": {"status": "success"},
            },
        )
        assert response3.status_code == 200


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_root_endpoint(self) -> None:
        """Test the root health check endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Notification Service" in data["message"]

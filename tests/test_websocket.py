"""Tests for WebSocket functionality."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.events import EventBase, EventType
from app.models.state import JobState, JobStatus
from app.models.websocket import SubscribeMessage
from app.services.websocket import WebSocketManager


# Mock WebSocket class for testing
class MockWebSocket:
    """Mock WebSocket for testing."""

    def __init__(self) -> None:
        """Initialize mock WebSocket."""
        self.sent_messages: list[dict] = []
        self.accepted: bool = False
        self.closed: bool = False
        self.close_code: int | None = None
        self.close_reason: str | None = None

    async def accept(self) -> None:
        """Accept WebSocket connection."""
        self.accepted = True

    async def send_json(self, data: dict) -> None:
        """Send JSON data through WebSocket.

        Args:
            data: The JSON data to send.
        """
        self.sent_messages.append(data)

    async def close(self, code: int = 1000, reason: str = "") -> None:
        """Close WebSocket connection.

        Args:
            code: The close code.
            reason: The close reason.
        """
        self.closed = True
        self.close_code = code
        self.close_reason = reason


# Fixtures
@pytest.fixture
def mock_websocket() -> MockWebSocket:
    """Return a mock WebSocket for testing.

    Returns:
        A MockWebSocket instance.
    """
    return MockWebSocket()


@pytest.fixture
def ws_manager() -> WebSocketManager:
    """Return a WebSocketManager instance for testing.

    Returns:
        A WebSocketManager instance.
    """
    return WebSocketManager()


@pytest.fixture
def sample_timestamp() -> datetime:
    """Return a sample timestamp for testing.

    Returns:
        A datetime object in UTC timezone.
    """
    return datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def sample_event(sample_timestamp: datetime) -> EventBase:
    """Return a sample event for testing.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        An EventBase instance.
    """
    return EventBase(
        type=EventType.JOB_PROGRESS,
        product="import",
        job_id="job-123",
        timestamp=sample_timestamp,
        payload={"status": "running", "progress": 50},
    )


@pytest.fixture
def sample_state(sample_timestamp: datetime) -> JobState:
    """Return a sample job state for testing.

    Args:
        sample_timestamp: The timestamp fixture.

    Returns:
        A JobState instance.
    """
    return JobState(
        job_id="job-123",
        product="import",
        status=JobStatus.RUNNING,
        progress=50,
        updated_at=sample_timestamp,
    )


# Unit Tests for SubscribeMessage
class TestSubscribeMessage:
    """Tests for SubscribeMessage model."""

    def test_valid_subscribe_message(self) -> None:
        """Test creating a valid subscribe message."""
        msg = SubscribeMessage(action="subscribe", job_id="job-123")
        assert msg.action == "subscribe"
        assert msg.job_id == "job-123"

    def test_subscribe_message_defaults_to_subscribe(self) -> None:
        """Test that action defaults to 'subscribe'."""
        msg = SubscribeMessage(job_id="job-123")
        assert msg.action == "subscribe"

    def test_subscribe_message_requires_job_id(self) -> None:
        """Test that job_id is required."""
        with pytest.raises(ValidationError):
            SubscribeMessage(action="subscribe", job_id="")

    def test_subscribe_message_rejects_invalid_action(self) -> None:
        """Test that only 'subscribe' action is accepted."""
        with pytest.raises(ValidationError):
            SubscribeMessage(action="unsubscribe", job_id="job-123")


# Unit Tests for WebSocketManager
class TestWebSocketManagerSubscribe:
    """Tests for WebSocketManager.subscribe method."""

    @pytest.mark.asyncio
    async def test_subscribe_adds_connection_to_job_id(
        self, ws_manager: WebSocketManager, mock_websocket: MockWebSocket
    ) -> None:
        """Test that subscribe adds connection to correct job_id."""
        await ws_manager.subscribe("job-123", mock_websocket)
        assert "job-123" in ws_manager._connections
        assert mock_websocket in ws_manager._connections["job-123"]

    @pytest.mark.asyncio
    async def test_subscribe_stores_reverse_mapping(
        self, ws_manager: WebSocketManager, mock_websocket: MockWebSocket
    ) -> None:
        """Test that subscribe stores reverse mapping."""
        await ws_manager.subscribe("job-123", mock_websocket)
        assert ws_manager._job_mapping[mock_websocket] == "job-123"

    @pytest.mark.asyncio
    async def test_subscribe_multiple_connections(
        self, ws_manager: WebSocketManager
    ) -> None:
        """Test that multiple connections can subscribe to same job."""
        ws1 = MockWebSocket()
        ws2 = MockWebSocket()
        await ws_manager.subscribe("job-123", ws1)
        await ws_manager.subscribe("job-123", ws2)
        assert len(ws_manager._connections["job-123"]) == 2


class TestWebSocketManagerUnsubscribe:
    """Tests for WebSocketManager.unsubscribe method."""

    @pytest.mark.asyncio
    async def test_unsubscribe_removes_connection(
        self, ws_manager: WebSocketManager, mock_websocket: MockWebSocket
    ) -> None:
        """Test that unsubscribe removes connection from job."""
        await ws_manager.subscribe("job-123", mock_websocket)
        await ws_manager.unsubscribe(mock_websocket)
        assert mock_websocket not in ws_manager._connections.get(
            "job-123", set()
        )

    @pytest.mark.asyncio
    async def test_unsubscribe_cleans_up_reverse_mapping(
        self, ws_manager: WebSocketManager, mock_websocket: MockWebSocket
    ) -> None:
        """Test that unsubscribe cleans up reverse mapping."""
        await ws_manager.subscribe("job-123", mock_websocket)
        await ws_manager.unsubscribe(mock_websocket)
        assert mock_websocket not in ws_manager._job_mapping

    @pytest.mark.asyncio
    async def test_unsubscribe_nonexistent_connection(
        self, ws_manager: WebSocketManager, mock_websocket: MockWebSocket
    ) -> None:
        """Test that unsubscribe handles non-existent connection gracefully."""
        # Should not raise an error
        await ws_manager.unsubscribe(mock_websocket)


class TestWebSocketManagerBroadcast:
    """Tests for WebSocketManager.broadcast method."""

    @pytest.mark.asyncio
    async def test_broadcast_sends_to_all_subscribers(
        self,
        ws_manager: WebSocketManager,
        sample_event: EventBase,
    ) -> None:
        """Test that broadcast sends event to all subscribers."""
        ws1 = MockWebSocket()
        ws2 = MockWebSocket()
        await ws_manager.subscribe("job-123", ws1)
        await ws_manager.subscribe("job-123", ws2)

        await ws_manager.broadcast("job-123", sample_event)

        assert len(ws1.sent_messages) == 1
        assert len(ws2.sent_messages) == 1
        assert ws1.sent_messages[0] == sample_event.model_dump(mode="json")
        assert ws2.sent_messages[0] == sample_event.model_dump(mode="json")

    @pytest.mark.asyncio
    async def test_broadcast_handles_connection_errors(
        self,
        ws_manager: WebSocketManager,
        sample_event: EventBase,
    ) -> None:
        """Test that broadcast handles connection errors gracefully."""
        ws1 = MockWebSocket()

        # Create a failing WebSocket
        class FailingWebSocket(MockWebSocket):
            async def send_json(self, data: dict) -> None:  # type: ignore[override]
                raise RuntimeError("Connection failed")

        ws2 = FailingWebSocket()
        await ws_manager.subscribe("job-123", ws1)
        await ws_manager.subscribe("job-123", ws2)

        # Should not raise an error
        await ws_manager.broadcast("job-123", sample_event)

        # ws1 should receive message
        assert len(ws1.sent_messages) == 1
        # ws2 should be removed from subscribers
        assert ws2 not in ws_manager._connections.get("job-123", set())

    @pytest.mark.asyncio
    async def test_broadcast_removes_failed_connections(
        self,
        ws_manager: WebSocketManager,
        sample_event: EventBase,
    ) -> None:
        """Test that broadcast removes failed connections."""

        class FailingWebSocket(MockWebSocket):
            async def send_json(self, data: dict) -> None:  # type: ignore[override]
                raise RuntimeError("Connection failed")

        ws1 = FailingWebSocket()
        ws2 = FailingWebSocket()
        await ws_manager.subscribe("job-123", ws1)
        await ws_manager.subscribe("job-123", ws2)

        await ws_manager.broadcast("job-123", sample_event)

        # Both connections should be removed
        assert "job-123" not in ws_manager._connections
        assert ws1 not in ws_manager._job_mapping
        assert ws2 not in ws_manager._job_mapping

    @pytest.mark.asyncio
    async def test_broadcast_no_subscribers(
        self, ws_manager: WebSocketManager, sample_event: EventBase
    ) -> None:
        """Test that broadcast handles no subscribers gracefully."""
        # Should not raise an error
        await ws_manager.broadcast("job-123", sample_event)


class TestWebSocketManagerSendState:
    """Tests for WebSocketManager.send_state method."""

    @pytest.mark.asyncio
    async def test_send_state_sends_to_connection(
        self,
        ws_manager: WebSocketManager,
        mock_websocket: MockWebSocket,
        sample_state: JobState,
    ) -> None:
        """Test that send_state sends state to connection."""
        await ws_manager.send_state(mock_websocket, sample_state)
        assert len(mock_websocket.sent_messages) == 1
        assert mock_websocket.sent_messages[0] == sample_state.model_dump(
            mode="json"
        )

    @pytest.mark.asyncio
    async def test_send_state_raises_on_error(
        self,
        ws_manager: WebSocketManager,
        sample_state: JobState,
    ) -> None:
        """Test that send_state raises RuntimeError on failure."""

        class FailingWebSocket(MockWebSocket):
            async def send_json(self, data: dict) -> None:  # type: ignore[override]
                raise RuntimeError("Connection failed")

        ws = FailingWebSocket()
        with pytest.raises(RuntimeError, match="Failed to send state"):
            await ws_manager.send_state(ws, sample_state)

"""Analytics service interface for V2 session tracking."""

from abc import ABC, abstractmethod
from typing import Any
from datetime import datetime


class AnalyticsService(ABC):
    """
    Abstract interface for session analytics and insights.

    V2 Implementation will provide:
    - Session duration and engagement tracking
    - Sentiment analysis over time
    - Topic clustering and trends
    - Outcome measurement
    - Usage patterns and peak times
    """

    @abstractmethod
    async def track_session_start(
        self,
        session_id: str,
        user_id: str | None = None,
        channel: str = "unknown",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Track the start of a therapy session.

        Args:
            session_id: Unique session identifier
            user_id: Optional user identifier
            channel: Communication channel (livekit, twilio)
            metadata: Optional metadata
        """
        pass

    @abstractmethod
    async def track_session_end(
        self,
        session_id: str,
        duration_seconds: float,
        message_count: int,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Track the end of a therapy session.

        Args:
            session_id: Unique session identifier
            duration_seconds: Total session duration
            message_count: Number of messages exchanged
            metadata: Optional metadata (sentiment, topics, etc.)
        """
        pass

    @abstractmethod
    async def track_event(
        self,
        session_id: str,
        event_type: str,
        event_data: dict[str, Any] | None = None,
    ) -> None:
        """
        Track a specific event during a session.

        Args:
            session_id: Unique session identifier
            event_type: Type of event (crisis_detected, topic_change, etc.)
            event_data: Event-specific data
        """
        pass

    @abstractmethod
    async def get_user_stats(
        self,
        user_id: str,
        since: datetime | None = None,
    ) -> dict[str, Any]:
        """
        Get aggregated statistics for a user.

        Args:
            user_id: Unique user identifier
            since: Optional start date for stats

        Returns:
            Dictionary with user statistics
        """
        pass


class NoOpAnalyticsService(AnalyticsService):
    """
    No-op analytics service for V1.

    All tracking operations are silently ignored.
    Replace with a real implementation in V2.
    """

    async def track_session_start(
        self,
        session_id: str,
        user_id: str | None = None,
        channel: str = "unknown",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """No-op: session start not tracked."""
        pass

    async def track_session_end(
        self,
        session_id: str,
        duration_seconds: float,
        message_count: int,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """No-op: session end not tracked."""
        pass

    async def track_event(
        self,
        session_id: str,
        event_type: str,
        event_data: dict[str, Any] | None = None,
    ) -> None:
        """No-op: event not tracked."""
        pass

    async def get_user_stats(
        self,
        user_id: str,
        since: datetime | None = None,
    ) -> dict[str, Any]:
        """No-op: returns empty stats."""
        return {
            "total_sessions": 0,
            "total_duration_minutes": 0,
            "average_session_length_minutes": 0,
        }

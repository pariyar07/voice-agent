"""Session management with time tracking and conversation history."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Literal
import uuid


@dataclass
class Message:
    """A single message in the conversation history."""

    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Session:
    """
    Represents a therapy session with state tracking.

    Tracks conversation history, session timing, and channel metadata.
    Sessions are limited to 30 minutes by default.
    """

    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    channel: Literal["livekit", "twilio"] = "livekit"
    voice_gender: Literal["male", "female"] = "female"
    started_at: datetime = field(default_factory=datetime.utcnow)
    max_duration: timedelta = field(default_factory=lambda: timedelta(minutes=30))
    history: list[Message] = field(default_factory=list)
    user_id: str | None = None
    phone_number: str | None = None
    _warned_time_limit: bool = field(default=False, repr=False)

    def is_time_exceeded(self) -> bool:
        """Check if session has exceeded the maximum duration."""
        return datetime.utcnow() - self.started_at > self.max_duration

    def time_remaining(self) -> timedelta:
        """Get remaining time in the session."""
        elapsed = datetime.utcnow() - self.started_at
        remaining = self.max_duration - elapsed
        return max(remaining, timedelta(0))

    def should_warn_time_limit(self, warn_at_minutes: int = 5) -> bool:
        """
        Check if we should warn the user about approaching time limit.

        Returns True only once when remaining time drops below threshold.
        """
        if self._warned_time_limit:
            return False

        remaining = self.time_remaining()
        if remaining <= timedelta(minutes=warn_at_minutes):
            self._warned_time_limit = True
            return True
        return False

    def add_message(self, role: Literal["user", "assistant", "system"], content: str) -> None:
        """Add a message to the conversation history."""
        self.history.append(Message(role=role, content=content))

    def get_history_for_llm(self) -> list[dict[str, str]]:
        """Get conversation history in format suitable for LLM APIs."""
        return [{"role": msg.role, "content": msg.content} for msg in self.history]

    @property
    def duration(self) -> timedelta:
        """Get current session duration."""
        return datetime.utcnow() - self.started_at

    @property
    def message_count(self) -> int:
        """Get total number of messages in the session."""
        return len(self.history)

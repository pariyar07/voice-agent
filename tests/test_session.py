"""Tests for Session class."""

import pytest
from datetime import datetime, timedelta
from src.core.session import Session, Message


class TestSession:
    """Test suite for Session class."""

    def test_session_creation_defaults(self):
        """Test that session creates with sensible defaults."""
        session = Session()

        assert session.session_id is not None
        assert session.channel == "livekit"
        assert session.voice_gender == "female"
        assert session.max_duration == timedelta(minutes=30)
        assert len(session.history) == 0

    def test_session_time_not_exceeded_initially(self):
        """Test that new sessions haven't exceeded time."""
        session = Session()

        assert session.is_time_exceeded() is False

    def test_session_time_exceeded_after_limit(self):
        """Test that time exceeded is detected correctly."""
        session = Session()
        session.started_at = datetime.utcnow() - timedelta(minutes=31)

        assert session.is_time_exceeded() is True

    def test_time_remaining_calculation(self):
        """Test remaining time calculation."""
        session = Session()
        session.started_at = datetime.utcnow() - timedelta(minutes=10)

        remaining = session.time_remaining()

        # Should be approximately 20 minutes
        assert timedelta(minutes=19) < remaining < timedelta(minutes=21)

    def test_time_remaining_never_negative(self):
        """Test that remaining time never goes negative."""
        session = Session()
        session.started_at = datetime.utcnow() - timedelta(hours=2)

        remaining = session.time_remaining()

        assert remaining == timedelta(0)

    def test_warn_time_limit_triggers_once(self):
        """Test that time warning triggers only once."""
        session = Session()
        # 26 minutes elapsed = 4 minutes remaining
        session.started_at = datetime.utcnow() - timedelta(minutes=26)

        # First check should return True
        assert session.should_warn_time_limit(warn_at_minutes=5) is True

        # Second check should return False (already warned)
        assert session.should_warn_time_limit(warn_at_minutes=5) is False

    def test_warn_time_limit_not_triggered_early(self):
        """Test that warning doesn't trigger too early."""
        session = Session()
        # Only 10 minutes elapsed = 20 minutes remaining
        session.started_at = datetime.utcnow() - timedelta(minutes=10)

        assert session.should_warn_time_limit(warn_at_minutes=5) is False

    def test_add_message(self):
        """Test adding messages to history."""
        session = Session()

        session.add_message("user", "Hello")
        session.add_message("assistant", "Hi there!")

        assert len(session.history) == 2
        assert session.history[0].role == "user"
        assert session.history[0].content == "Hello"
        assert session.history[1].role == "assistant"

    def test_get_history_for_llm(self):
        """Test conversion of history for LLM API."""
        session = Session()
        session.add_message("user", "Hello")
        session.add_message("assistant", "Hi!")

        llm_history = session.get_history_for_llm()

        assert llm_history == [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi!"},
        ]

    def test_duration_property(self):
        """Test duration property."""
        session = Session()
        session.started_at = datetime.utcnow() - timedelta(minutes=15)

        duration = session.duration

        assert timedelta(minutes=14) < duration < timedelta(minutes=16)

    def test_message_count_property(self):
        """Test message_count property."""
        session = Session()
        session.add_message("user", "One")
        session.add_message("assistant", "Two")
        session.add_message("user", "Three")

        assert session.message_count == 3


class TestMessage:
    """Test suite for Message class."""

    def test_message_creation(self):
        """Test message creation with defaults."""
        msg = Message(role="user", content="Hello")

        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.timestamp is not None

    def test_message_roles(self):
        """Test different message roles."""
        user_msg = Message(role="user", content="Hi")
        assistant_msg = Message(role="assistant", content="Hello")
        system_msg = Message(role="system", content="Context")

        assert user_msg.role == "user"
        assert assistant_msg.role == "assistant"
        assert system_msg.role == "system"

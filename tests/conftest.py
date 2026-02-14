"""Pytest configuration and fixtures for AI Therapist tests."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime, timedelta

from src.core.session import Session
from src.core.persona import Persona, VoiceConfig


@pytest.fixture
def sample_persona() -> Persona:
    """Create a sample therapist persona for testing."""
    return Persona(
        name="test_therapist",
        display_name="Test Therapist",
        instructions="You are a test therapist.",
        greeting="Hello, I'm a test therapist. How can I help you?",
        voices={
            "male": VoiceConfig(
                name="Test Male",
                elevenlabs_voice_id="test_male_id",
                description="Test male voice",
            ),
            "female": VoiceConfig(
                name="Test Female",
                elevenlabs_voice_id="test_female_id",
                description="Test female voice",
            ),
        },
        crisis_keywords=["suicide", "kill myself", "self-harm", "hurt myself"],
        crisis_response="Please call 988 for immediate support.",
        wrap_up_message="Thank you for talking with me today.",
        session_limit_minutes=30,
    )


@pytest.fixture
def sample_session() -> Session:
    """Create a sample session for testing."""
    return Session(
        session_id="test-session-123",
        channel="livekit",
        voice_gender="female",
    )


@pytest.fixture
def expired_session() -> Session:
    """Create a session that has exceeded its time limit."""
    session = Session(
        session_id="expired-session-456",
        channel="twilio",
        voice_gender="male",
    )
    # Set started_at to 31 minutes ago
    session.started_at = datetime.utcnow() - timedelta(minutes=31)
    return session


@pytest.fixture
def near_expiry_session() -> Session:
    """Create a session that is about to expire (< 5 min remaining)."""
    session = Session(
        session_id="near-expiry-session-789",
        channel="livekit",
        voice_gender="female",
    )
    # Set started_at to 26 minutes ago (4 min remaining)
    session.started_at = datetime.utcnow() - timedelta(minutes=26)
    return session


@pytest.fixture
def mock_llm():
    """Create a mock LLM service."""
    llm = MagicMock()
    llm.generate = AsyncMock(return_value="I understand how you feel. Can you tell me more?")
    llm.get_livekit_llm = MagicMock(return_value=MagicMock())
    return llm


@pytest.fixture
def mock_tts():
    """Create a mock TTS service."""
    tts = MagicMock()

    async def mock_synthesize(text, voice_id):
        yield b"fake_audio_chunk"

    tts.synthesize = mock_synthesize
    tts.get_livekit_tts = MagicMock(return_value=MagicMock())
    return tts


@pytest.fixture
def mock_stt():
    """Create a mock STT service."""
    stt = MagicMock()
    stt.transcribe = AsyncMock(return_value="Hello, I need some help.")
    stt.get_livekit_stt = MagicMock(return_value=MagicMock())
    return stt

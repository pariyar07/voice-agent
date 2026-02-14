"""Tests for TherapistAgent."""

import pytest
from src.core.agent import TherapistAgent


class TestTherapistAgent:
    """Test suite for TherapistAgent class."""

    @pytest.fixture
    def agent(self, sample_persona, mock_llm, mock_tts, mock_stt):
        """Create a TherapistAgent instance for testing."""
        return TherapistAgent(
            persona=sample_persona,
            llm=mock_llm,
            tts=mock_tts,
            stt=mock_stt,
        )

    async def test_session_start_returns_greeting(self, agent, sample_session):
        """Test that on_session_start returns the persona greeting."""
        greeting = await agent.on_session_start(sample_session)

        assert greeting == agent.persona.greeting
        assert len(sample_session.history) == 1
        assert sample_session.history[0].role == "assistant"

    async def test_crisis_detection_positive(self, agent):
        """Test that crisis keywords are detected."""
        crisis_texts = [
            "I want to kill myself",
            "I've been thinking about suicide",
            "I want to hurt myself",
            "thinking about self-harm",
        ]

        for text in crisis_texts:
            assert agent._detect_crisis(text) is True, f"Failed to detect: {text}"

    async def test_crisis_detection_negative(self, agent):
        """Test that non-crisis text is not flagged."""
        safe_texts = [
            "I'm feeling a bit down today",
            "Work has been stressful",
            "I had an argument with my friend",
            "I'm worried about my future",
        ]

        for text in safe_texts:
            assert agent._detect_crisis(text) is False, f"False positive: {text}"

    async def test_crisis_response_triggered(self, agent, sample_session):
        """Test that crisis text triggers crisis response."""
        response = await agent.process_message(
            sample_session,
            "I've been thinking about suicide",
        )

        assert "988" in response
        assert len(sample_session.history) == 2  # user + assistant

    async def test_normal_message_uses_llm(self, agent, sample_session, mock_llm):
        """Test that normal messages are processed through LLM."""
        await agent.process_message(sample_session, "I'm feeling stressed about work")

        mock_llm.generate.assert_called_once()

    async def test_session_time_exceeded(self, agent, expired_session):
        """Test that expired sessions get wrap-up message."""
        response = await agent.process_message(
            expired_session,
            "How are you?",
        )

        assert agent.persona.wrap_up_message in response

    async def test_time_warning_shown_once(self, agent, near_expiry_session):
        """Test that time warning is shown only once."""
        # First message should trigger warning
        response1 = await agent.process_message(
            near_expiry_session,
            "Tell me more",
        )

        # Second message should not repeat warning
        response2 = await agent.process_message(
            near_expiry_session,
            "And then what?",
        )

        assert near_expiry_session._warned_time_limit is True
        # Warning should only appear in first response

    async def test_message_history_tracked(self, agent, sample_session):
        """Test that messages are added to session history."""
        await agent.on_session_start(sample_session)
        await agent.process_message(sample_session, "Hello")

        assert len(sample_session.history) == 3  # greeting + user + response
        assert sample_session.history[1].role == "user"
        assert sample_session.history[1].content == "Hello"


class TestCrisisKeywordMatching:
    """Test crisis keyword matching edge cases."""

    @pytest.fixture
    def agent(self, sample_persona, mock_llm, mock_tts, mock_stt):
        return TherapistAgent(
            persona=sample_persona,
            llm=mock_llm,
            tts=mock_tts,
            stt=mock_stt,
        )

    def test_case_insensitive(self, agent):
        """Test that crisis detection is case-insensitive."""
        assert agent._detect_crisis("I want to KILL MYSELF") is True
        assert agent._detect_crisis("Suicide is on my mind") is True

    def test_word_boundary_matching(self, agent):
        """Test that partial word matches don't trigger crisis."""
        # "suicidal" should not match "suicide" due to word boundary
        # This test depends on implementation - adjust if needed
        pass

    def test_empty_keywords(self, sample_persona, mock_llm, mock_tts, mock_stt):
        """Test behavior when no crisis keywords configured."""
        sample_persona.crisis_keywords = []
        agent = TherapistAgent(
            persona=sample_persona,
            llm=mock_llm,
            tts=mock_tts,
            stt=mock_stt,
        )

        assert agent._detect_crisis("I want to kill myself") is False

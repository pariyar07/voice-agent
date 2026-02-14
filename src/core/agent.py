"""Agent interface and TherapistAgent implementation."""

from abc import ABC, abstractmethod
import re
from typing import TYPE_CHECKING

from .persona import Persona
from .session import Session

if TYPE_CHECKING:
    from .services.llm_service import LLMService
    from .services.tts_service import TTSService
    from .services.stt_service import STTService
    from ..extensions.memory.interface import MemoryService
    from ..extensions.analytics.interface import AnalyticsService


class AgentInterface(ABC):
    """Abstract interface for conversation agents."""

    @abstractmethod
    async def on_session_start(self, session: Session) -> str:
        """
        Handle session start.

        Args:
            session: The new session

        Returns:
            Greeting message to send to the user
        """
        pass

    @abstractmethod
    async def process_message(self, session: Session, text: str) -> str:
        """
        Process a user message and generate a response.

        Args:
            session: Current session
            text: User's message text

        Returns:
            Agent's response text
        """
        pass

    @abstractmethod
    async def on_session_end(self, session: Session) -> str | None:
        """
        Handle session end.

        Args:
            session: The ending session

        Returns:
            Optional farewell message
        """
        pass


class TherapistAgent(AgentInterface):
    """
    AI Therapist agent using CBT and Active Listening techniques.

    Provides therapeutic conversations with crisis detection,
    session time management, and configurable personas.
    """

    def __init__(
        self,
        persona: Persona,
        llm: "LLMService",
        tts: "TTSService",
        stt: "STTService | None" = None,
        memory: "MemoryService | None" = None,
        analytics: "AnalyticsService | None" = None,
    ):
        """
        Initialize the therapist agent.

        Args:
            persona: Persona configuration
            llm: LLM service for generating responses
            tts: TTS service for voice synthesis
            stt: Optional STT service for transcription
            memory: Optional memory service (V2)
            analytics: Optional analytics service (V2)
        """
        self.persona = persona
        self.llm = llm
        self.tts = tts
        self.stt = stt
        self.memory = memory
        self.analytics = analytics

    async def on_session_start(self, session: Session) -> str:
        """Return the persona's greeting with AI disclosure."""
        session.add_message("assistant", self.persona.greeting)
        return self.persona.greeting

    async def process_message(self, session: Session, text: str) -> str:
        """
        Process user message through therapeutic conversation flow.

        Checks for:
        1. Crisis keywords -> immediate crisis response
        2. Session time limit -> wrap-up message
        3. Normal flow -> LLM-generated therapeutic response
        """
        # Add user message to history
        session.add_message("user", text)

        # Check for crisis situation
        if self._detect_crisis(text):
            response = self._get_crisis_response()
            session.add_message("assistant", response)
            return response

        # Check if approaching session end (5 min warning)
        if session.should_warn_time_limit(warn_at_minutes=5):
            time_warning = self._get_time_warning()
            # Prepend warning to response
            base_response = await self._generate_therapeutic_response(session)
            response = f"{time_warning}\n\n{base_response}"
            session.add_message("assistant", response)
            return response

        # Check if session time exceeded
        if session.is_time_exceeded():
            response = self._get_wrap_up_message()
            session.add_message("assistant", response)
            return response

        # Generate normal therapeutic response
        response = await self._generate_therapeutic_response(session)
        session.add_message("assistant", response)

        return response

    async def on_session_end(self, session: Session) -> str | None:
        """Handle session cleanup and optional farewell."""
        # V2: Store conversation to memory
        if self.memory:
            await self.memory.store_conversation(
                user_id=session.user_id or session.session_id,
                messages=session.get_history_for_llm(),
            )

        # V2: Log analytics
        if self.analytics:
            await self.analytics.track_session_end(
                session_id=session.session_id,
                duration_seconds=session.duration.total_seconds(),
                message_count=session.message_count,
            )

        return None

    def _detect_crisis(self, text: str) -> bool:
        """
        Detect if user message contains crisis indicators.

        Uses keyword matching against configured crisis keywords.
        """
        if not self.persona.crisis_keywords:
            return False

        text_lower = text.lower()

        for keyword in self.persona.crisis_keywords:
            # Use word boundary matching to avoid false positives
            pattern = r"\b" + re.escape(keyword.lower()) + r"\b"
            if re.search(pattern, text_lower):
                return True

        return False

    def _get_crisis_response(self) -> str:
        """Get the configured crisis response."""
        if self.persona.crisis_response:
            return self.persona.crisis_response

        # Fallback crisis response
        return (
            "I hear that you're going through something really difficult right now. "
            "Your safety is the most important thing. "
            "Please reach out to the 988 Suicide and Crisis Lifeline by calling or texting 988. "
            "They have trained counselors available 24/7 who can help."
        )

    def _get_time_warning(self) -> str:
        """Get a gentle warning about approaching session end."""
        return (
            "I want to let you know that we have about 5 minutes left in our session. "
            "Let's make sure we address anything that feels most important to you."
        )

    def _get_wrap_up_message(self) -> str:
        """Get the session wrap-up message."""
        if self.persona.wrap_up_message:
            return self.persona.wrap_up_message

        # Fallback wrap-up
        return (
            "We've reached the end of our session time. "
            "I want to thank you for sharing with me today. "
            "Remember, reaching out for support is a sign of strength. "
            "Take care of yourself."
        )

    async def _generate_therapeutic_response(self, session: Session) -> str:
        """Generate a therapeutic response using the LLM."""
        # V2: Retrieve relevant context from memory
        context = ""
        if self.memory and session.user_id:
            relevant_context = await self.memory.retrieve_context(
                user_id=session.user_id,
                query=session.history[-1].content if session.history else "",
            )
            if relevant_context:
                context = "\n".join(
                    f"[Previous session] {msg.get('content', '')}"
                    for msg in relevant_context
                )

        # Build system prompt
        system_prompt = self.persona.instructions
        if context:
            system_prompt = f"{system_prompt}\n\n## Context from previous sessions:\n{context}"

        # Generate response
        response = await self.llm.generate(
            messages=session.get_history_for_llm(),
            system_prompt=system_prompt,
        )

        return response

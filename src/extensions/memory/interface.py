"""Memory service interface for V2 RAG and conversation storage."""

from abc import ABC, abstractmethod
from typing import Any


class MemoryService(ABC):
    """
    Abstract interface for conversation memory and RAG.

    V2 Implementation will provide:
    - Long-term conversation storage
    - Semantic search across past conversations
    - User profile and preference tracking
    - Session summarization
    """

    @abstractmethod
    async def store_conversation(
        self,
        user_id: str,
        messages: list[dict[str, str]],
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Store a conversation in long-term memory.

        Args:
            user_id: Unique user identifier
            messages: List of messages in OpenAI format
            metadata: Optional metadata (session_id, duration, etc.)
        """
        pass

    @abstractmethod
    async def retrieve_context(
        self,
        user_id: str,
        query: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """
        Retrieve relevant context from past conversations.

        Args:
            user_id: Unique user identifier
            query: Current query to find relevant context for
            limit: Maximum number of context items to return

        Returns:
            List of relevant conversation excerpts
        """
        pass

    @abstractmethod
    async def get_user_summary(self, user_id: str) -> str | None:
        """
        Get a summary of the user's therapy journey.

        Args:
            user_id: Unique user identifier

        Returns:
            Summary text or None if no history exists
        """
        pass

    @abstractmethod
    async def update_user_profile(
        self,
        user_id: str,
        updates: dict[str, Any],
    ) -> None:
        """
        Update user profile with learned preferences.

        Args:
            user_id: Unique user identifier
            updates: Profile updates to merge
        """
        pass


class NoOpMemoryService(MemoryService):
    """
    No-op memory service for V1.

    All operations are pass-through with no actual storage.
    Replace with a real implementation in V2.
    """

    async def store_conversation(
        self,
        user_id: str,
        messages: list[dict[str, str]],
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """No-op: conversation not stored."""
        pass

    async def retrieve_context(
        self,
        user_id: str,
        query: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """No-op: no context available."""
        return []

    async def get_user_summary(self, user_id: str) -> str | None:
        """No-op: no summary available."""
        return None

    async def update_user_profile(
        self,
        user_id: str,
        updates: dict[str, Any],
    ) -> None:
        """No-op: profile not updated."""
        pass

"""Base channel adapter interface."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.agent import TherapistAgent
    from ..core.session import Session


class ChannelAdapter(ABC):
    """
    Abstract base class for communication channel adapters.

    Channel adapters bridge the TherapistAgent to specific communication
    platforms (LiveKit, Twilio, WhatsApp, etc.).
    """

    @abstractmethod
    async def start(self) -> None:
        """Start the channel adapter and begin accepting connections."""
        pass

    @abstractmethod
    async def stop(self) -> None:
        """Stop the channel adapter and cleanup resources."""
        pass

    @abstractmethod
    async def send_message(self, session: "Session", message: str) -> None:
        """
        Send a text message to the user.

        Args:
            session: Current session
            message: Message text to send
        """
        pass

    @abstractmethod
    async def send_audio(self, session: "Session", audio_data: bytes) -> None:
        """
        Send audio data to the user.

        Args:
            session: Current session
            audio_data: Audio bytes to send
        """
        pass

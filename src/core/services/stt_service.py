"""STT service abstraction with Deepgram implementation."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from livekit.plugins import deepgram as livekit_deepgram


class STTService(ABC):
    """Abstract base class for Speech-to-Text services."""

    @abstractmethod
    async def transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe audio to text.

        Args:
            audio_data: Audio data bytes

        Returns:
            Transcribed text
        """
        pass

    @abstractmethod
    def get_livekit_stt(self) -> "livekit_deepgram.STT":
        """Get a LiveKit-compatible STT instance."""
        pass


class DeepgramService(STTService):
    """Deepgram STT implementation."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "nova-2",
        language: str = "en-US",
    ):
        """
        Initialize Deepgram service.

        Args:
            api_key: Deepgram API key (defaults to DEEPGRAM_API_KEY env var)
            model: Deepgram model to use
            language: Language code for transcription
        """
        self.api_key = api_key
        self.model = model
        self.language = language
        self._livekit_stt: "livekit_deepgram.STT | None" = None

    async def transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe audio using Deepgram API.

        Note: For real-time voice applications, prefer using get_livekit_stt()
        which handles streaming transcription more efficiently.
        """
        import httpx

        api_key = self.api_key
        if api_key is None:
            import os

            api_key = os.environ["DEEPGRAM_API_KEY"]

        url = "https://api.deepgram.com/v1/listen"
        params = {
            "model": self.model,
            "language": self.language,
            "punctuate": "true",
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                params=params,
                headers={
                    "Authorization": f"Token {api_key}",
                    "Content-Type": "audio/wav",
                },
                content=audio_data,
            )
            response.raise_for_status()
            result = response.json()

        # Extract transcript from Deepgram response
        try:
            return result["results"]["channels"][0]["alternatives"][0]["transcript"]
        except (KeyError, IndexError):
            return ""

    def get_livekit_stt(self) -> "livekit_deepgram.STT":
        """Get a LiveKit-compatible STT instance."""
        if self._livekit_stt is None:
            from livekit.plugins import deepgram as livekit_deepgram

            # Build kwargs, only including api_key if explicitly provided
            kwargs = {
                "model": self.model,
                "language": self.language,
            }
            if self.api_key:
                kwargs["api_key"] = self.api_key

            self._livekit_stt = livekit_deepgram.STT(**kwargs)

        return self._livekit_stt

    @classmethod
    def from_env(cls) -> "DeepgramService":
        """Create service from environment variables."""
        import os

        return cls(
            api_key=os.getenv("DEEPGRAM_API_KEY"),
            model=os.getenv("DEEPGRAM_MODEL", "nova-2"),
            language=os.getenv("DEEPGRAM_LANGUAGE", "en-US"),
        )

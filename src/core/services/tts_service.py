"""TTS service abstraction with ElevenLabs implementation."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, AsyncIterator

if TYPE_CHECKING:
    from livekit.plugins import elevenlabs as livekit_elevenlabs


class TTSService(ABC):
    """Abstract base class for Text-to-Speech services."""

    @abstractmethod
    async def synthesize(self, text: str, voice_id: str) -> AsyncIterator[bytes]:
        """
        Synthesize text to speech audio.

        Args:
            text: Text to synthesize
            voice_id: Voice identifier

        Yields:
            Audio data chunks
        """
        pass

    @abstractmethod
    def get_livekit_tts(self, voice_id: str) -> "livekit_elevenlabs.TTS":
        """Get a LiveKit-compatible TTS instance for the specified voice."""
        pass


class ElevenLabsService(TTSService):
    """ElevenLabs TTS implementation."""

    def __init__(
        self,
        api_key: str | None = None,
        model_id: str = "eleven_turbo_v2_5",
    ):
        """
        Initialize ElevenLabs service.

        Args:
            api_key: ElevenLabs API key (defaults to ELEVENLABS_API_KEY env var)
            model_id: ElevenLabs model to use
        """
        self.api_key = api_key
        self.model_id = model_id
        self._livekit_tts_cache: dict[str, "livekit_elevenlabs.TTS"] = {}

    async def synthesize(self, text: str, voice_id: str) -> AsyncIterator[bytes]:
        """
        Synthesize text using ElevenLabs API.

        Note: For real-time voice applications, prefer using get_livekit_tts()
        which handles streaming more efficiently.
        """
        import httpx

        api_key = self.api_key
        if api_key is None:
            import os

            api_key = os.environ["ELEVENLABS_API_KEY"]

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream"

        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                url,
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": self.model_id,
                },
            ) as response:
                async for chunk in response.aiter_bytes():
                    yield chunk

    def get_livekit_tts(
        self,
        voice_id: str,
        stability: float = 0.75,
        similarity_boost: float = 0.75,
        style: float = 0.0,
        use_speaker_boost: bool = True,
    ) -> "livekit_elevenlabs.TTS":
        """Get a LiveKit-compatible TTS instance for the specified voice."""
        cache_key = f"{voice_id}:{stability}:{similarity_boost}:{style}:{use_speaker_boost}"

        if cache_key not in self._livekit_tts_cache:
            from livekit.plugins import elevenlabs as livekit_elevenlabs

            # Build kwargs, only including api_key if explicitly provided
            kwargs = {
                "voice_id": voice_id,
                "model_id": self.model_id,
            }
            if self.api_key:
                kwargs["api_key"] = self.api_key

            self._livekit_tts_cache[cache_key] = livekit_elevenlabs.TTS(**kwargs)

        return self._livekit_tts_cache[cache_key]

    @classmethod
    def from_env(cls) -> "ElevenLabsService":
        """Create service from environment variables."""
        import os

        return cls(
            api_key=os.getenv("ELEVENLABS_API_KEY"),
            model_id=os.getenv("ELEVENLABS_MODEL_ID", "eleven_turbo_v2_5"),
        )

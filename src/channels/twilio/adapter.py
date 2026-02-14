"""Twilio channel adapter for bidirectional audio streaming."""

import asyncio
import base64
import json
import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
import logging

if TYPE_CHECKING:
    from ...core.agent import TherapistAgent
    from ...core.session import Session
    from fastapi import WebSocket

logger = logging.getLogger(__name__)


@dataclass
class TwilioStreamState:
    """State for a Twilio media stream connection."""

    stream_sid: str | None = None
    call_sid: str | None = None
    voice_gender: str = "female"
    audio_buffer: list[bytes] = field(default_factory=list)
    is_connected: bool = False


class TwilioAdapter:
    """
    Adapter for handling Twilio voice calls.

    Manages bidirectional audio streaming between Twilio and the
    TherapistAgent, handling speech-to-text, response generation,
    and text-to-speech in real-time.
    """

    def __init__(
        self,
        therapist: "TherapistAgent",
        sample_rate: int = 8000,
    ):
        """
        Initialize the Twilio adapter.

        Args:
            therapist: The TherapistAgent to use
            sample_rate: Audio sample rate (Twilio uses 8kHz mulaw)
        """
        self.therapist = therapist
        self.sample_rate = sample_rate
        self._active_streams: dict[str, TwilioStreamState] = {}

    async def handle_media_stream(
        self,
        websocket: "WebSocket",
        voice_gender: str | None = None,
    ) -> None:
        """
        Handle a Twilio media stream WebSocket connection.

        Args:
            websocket: FastAPI WebSocket connection
            voice_gender: Voice gender for this call
        """
        from ...core.session import Session

        state = TwilioStreamState(
            voice_gender=voice_gender or random.choice(["male", "female"])
        )

        # Create session for this call
        session = Session(
            channel="twilio",
            voice_gender=state.voice_gender,
        )

        try:
            await self._process_stream(websocket, session, state)
        except Exception as e:
            logger.exception(f"Error in media stream: {e}")
        finally:
            if state.stream_sid:
                self._active_streams.pop(state.stream_sid, None)
            await self.therapist.on_session_end(session)

    async def _process_stream(
        self,
        websocket: "WebSocket",
        session: "Session",
        state: TwilioStreamState,
    ) -> None:
        """Process the WebSocket stream messages."""
        async for message in websocket.iter_text():
            data = json.loads(message)
            event_type = data.get("event")

            if event_type == "connected":
                state.is_connected = True
                logger.info("Twilio stream connected")

            elif event_type == "start":
                state.stream_sid = data.get("streamSid")
                state.call_sid = data.get("start", {}).get("callSid")
                self._active_streams[state.stream_sid] = state

                logger.info(f"Stream started: {state.stream_sid}")

                # Send greeting
                await self._send_greeting(websocket, session, state)

            elif event_type == "media":
                # Receive audio from caller
                payload = data.get("media", {}).get("payload")
                if payload:
                    audio_chunk = base64.b64decode(payload)
                    state.audio_buffer.append(audio_chunk)

            elif event_type == "mark":
                # Audio playback completed
                mark_name = data.get("mark", {}).get("name")
                logger.debug(f"Mark received: {mark_name}")

            elif event_type == "stop":
                logger.info("Stream stopped")
                state.is_connected = False
                break

    async def _send_greeting(
        self,
        websocket: "WebSocket",
        session: "Session",
        state: TwilioStreamState,
    ) -> None:
        """Send the initial greeting to the caller."""
        greeting = await self.therapist.on_session_start(session)
        await self._send_audio_response(websocket, greeting, state)

    async def _send_audio_response(
        self,
        websocket: "WebSocket",
        text: str,
        state: TwilioStreamState,
    ) -> None:
        """
        Convert text to speech and send to Twilio.

        Args:
            websocket: WebSocket connection
            text: Text to speak
            state: Stream state
        """
        voice_id = self.therapist.persona.get_voice_id(state.voice_gender)

        # Generate audio using TTS service
        audio_chunks = []
        async for chunk in self.therapist.tts.synthesize(text, voice_id):
            audio_chunks.append(chunk)

        full_audio = b"".join(audio_chunks)

        # Convert to mulaw format for Twilio (8kHz, mono)
        mulaw_audio = self._convert_to_mulaw(full_audio)

        # Send audio in chunks
        chunk_size = 640  # 80ms at 8kHz
        for i in range(0, len(mulaw_audio), chunk_size):
            chunk = mulaw_audio[i : i + chunk_size]
            payload = base64.b64encode(chunk).decode("utf-8")

            await websocket.send_json(
                {
                    "event": "media",
                    "streamSid": state.stream_sid,
                    "media": {"payload": payload},
                }
            )

            # Small delay to prevent buffer overflow
            await asyncio.sleep(0.02)

        # Send mark to know when playback completes
        await websocket.send_json(
            {
                "event": "mark",
                "streamSid": state.stream_sid,
                "mark": {"name": f"response_{session.message_count}"},
            }
        )

    def _convert_to_mulaw(self, audio_data: bytes) -> bytes:
        """
        Convert audio to 8kHz mulaw format for Twilio.

        Note: This is a simplified implementation. For production,
        use a proper audio processing library like pydub or audioop.
        """
        try:
            import audioop

            # Assume input is 16-bit PCM at some sample rate
            # Convert to 8kHz mono mulaw

            # If stereo, convert to mono
            try:
                audio_data = audioop.tomono(audio_data, 2, 1, 1)
            except audioop.error:
                pass  # Already mono

            # Resample to 8kHz if needed (simplified - production should use proper resampling)
            # Convert to mu-law
            mulaw_data = audioop.lin2ulaw(audio_data, 2)

            return mulaw_data
        except ImportError:
            # Fallback: return raw audio (won't work correctly with Twilio)
            logger.warning("audioop not available, audio conversion may not work")
            return audio_data

    async def process_user_speech(
        self,
        websocket: "WebSocket",
        session: "Session",
        state: TwilioStreamState,
        audio_data: bytes,
    ) -> None:
        """
        Process user speech and generate response.

        Args:
            websocket: WebSocket connection
            session: Current session
            state: Stream state
            audio_data: Raw audio data from user
        """
        # Transcribe using STT
        if self.therapist.stt:
            text = await self.therapist.stt.transcribe(audio_data)
        else:
            logger.warning("No STT service configured")
            return

        if not text.strip():
            return

        # Process through therapist
        response = await self.therapist.process_message(session, text)

        # Send response audio
        await self._send_audio_response(websocket, response, state)

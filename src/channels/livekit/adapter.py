"""LiveKit channel adapter implementation."""

import random
from typing import TYPE_CHECKING

from livekit.agents import Agent, AgentSession, JobContext
from livekit.plugins import silero

if TYPE_CHECKING:
    from ...core.agent import TherapistAgent
    from ...core.persona import Persona


class LiveKitTherapistAgent(Agent):
    """
    Bridges TherapistAgent to LiveKit's Agent interface.

    This adapter wraps the platform-agnostic TherapistAgent and configures
    it for use with LiveKit's real-time voice infrastructure.
    """

    def __init__(
        self,
        therapist: "TherapistAgent",
        voice_gender: str | None = None,
    ):
        """
        Initialize the LiveKit adapter.

        Args:
            therapist: The underlying TherapistAgent
            voice_gender: Voice gender to use ("male" or "female").
                         If None, randomly assigned.
        """
        self.therapist = therapist

        # Random voice assignment if not specified
        self.voice_gender = voice_gender or random.choice(["male", "female"])

        # Get voice configuration based on gender
        voice_config = therapist.persona.get_voice_config(self.voice_gender)

        # Get LiveKit-compatible service instances
        livekit_llm = therapist.llm.get_livekit_llm()
        livekit_tts = therapist.tts.get_livekit_tts(
            voice_id=voice_config.elevenlabs_voice_id,
            stability=voice_config.stability,
            similarity_boost=voice_config.similarity_boost,
            style=voice_config.style,
            use_speaker_boost=voice_config.use_speaker_boost,
        )
        livekit_stt = therapist.stt.get_livekit_stt() if therapist.stt else None

        # Load VAD
        silero_vad = silero.VAD.load()

        super().__init__(
            instructions=therapist.persona.instructions,
            llm=livekit_llm,
            tts=livekit_tts,
            stt=livekit_stt,
            vad=silero_vad,
        )


class LiveKitAdapter:
    """
    High-level LiveKit adapter for running the therapist service.

    Handles the LiveKit worker lifecycle and session management.
    """

    def __init__(
        self,
        therapist: "TherapistAgent",
        voice_gender: str | None = None,
    ):
        """
        Initialize the LiveKit adapter.

        Args:
            therapist: The TherapistAgent to adapt
            voice_gender: Optional fixed voice gender
        """
        self.therapist = therapist
        self.voice_gender = voice_gender

    def create_agent(self) -> LiveKitTherapistAgent:
        """Create a new LiveKitTherapistAgent instance."""
        return LiveKitTherapistAgent(
            therapist=self.therapist,
            voice_gender=self.voice_gender,
        )

    async def handle_session(self, ctx: JobContext) -> None:
        """
        Handle a LiveKit session.

        This is the entrypoint function for LiveKit workers.
        """
        await ctx.connect()

        agent = self.create_agent()
        session = AgentSession()

        print(f"Starting session with voice: {agent.voice_gender}")

        await session.start(room=ctx.room, agent=agent)


def create_livekit_entrypoint(
    persona_path: str = "config/personas/therapist.yaml",
    voice_gender: str | None = None,
):
    """
    Create a LiveKit entrypoint function for the therapist agent.

    Args:
        persona_path: Path to persona YAML configuration
        voice_gender: Optional fixed voice gender

    Returns:
        Async entrypoint function for LiveKit workers
    """
    from ...core.persona import Persona
    from ...core.agent import TherapistAgent
    from ...core.services import AzureOpenAIService, ElevenLabsService, DeepgramService

    # Load persona
    persona = Persona.from_yaml(persona_path)

    # Initialize services
    llm = AzureOpenAIService.from_env()
    tts = ElevenLabsService.from_env()
    stt = DeepgramService.from_env()

    # Create therapist
    therapist = TherapistAgent(
        persona=persona,
        llm=llm,
        tts=tts,
        stt=stt,
    )

    # Create adapter
    adapter = LiveKitAdapter(therapist, voice_gender)

    async def entrypoint(ctx: JobContext):
        await adapter.handle_session(ctx)

    return entrypoint

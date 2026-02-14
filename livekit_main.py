"""LiveKit service entrypoint for the AI Therapist.

This is the explicit LiveKit entrypoint that uses the new modular architecture.
For backward compatibility, main.py continues to work with the existing API.
"""

import logging
import os

from dotenv import load_dotenv

# Load environment variables
_ = load_dotenv(override=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("ai-therapist-livekit")


def main():
    """Start the LiveKit voice agent worker."""
    from livekit.agents import AgentSession, JobContext, WorkerOptions
    from livekit.agents.cli import run_app

    from src.core.persona import Persona
    from src.core.agent import TherapistAgent
    from src.core.services import AzureOpenAIService, ElevenLabsService, DeepgramService
    from src.channels.livekit import LiveKitTherapistAgent

    # Load configuration
    persona_path = os.getenv("PERSONA_PATH", "config/personas/therapist.yaml")

    logger.info(f"Loading persona from: {persona_path}")

    # Initialize persona
    persona = Persona.from_yaml(persona_path)
    logger.info(f"Loaded persona: {persona.display_name}")
    logger.info(f"Available voices: {', '.join(persona.voices.keys())}")

    # Initialize services
    logger.info("Initializing AI services...")

    llm = AzureOpenAIService.from_env()
    logger.info("  LLM: Azure OpenAI initialized")

    tts = ElevenLabsService.from_env()
    logger.info("  TTS: ElevenLabs initialized")

    try:
        stt = DeepgramService.from_env()
        logger.info("  STT: Deepgram initialized")
    except Exception as e:
        logger.warning(f"  STT: Deepgram initialization failed: {e}")
        stt = None

    # Create therapist agent
    therapist = TherapistAgent(
        persona=persona,
        llm=llm,
        tts=tts,
        stt=stt,
    )
    logger.info("TherapistAgent created successfully")

    # Optional: fixed voice gender (None = random per session)
    fixed_voice_gender = os.getenv("VOICE_GENDER")  # "male", "female", or None

    async def entrypoint(ctx: JobContext):
        """LiveKit worker entrypoint."""
        await ctx.connect()

        # Create LiveKit adapter for this session
        agent = LiveKitTherapistAgent(
            therapist=therapist,
            voice_gender=fixed_voice_gender,
        )

        logger.info(f"Session starting with voice: {agent.voice_gender}")

        session = AgentSession()
        await session.start(room=ctx.room, agent=agent)

    # Print startup info
    logger.info("=" * 60)
    logger.info("AI Therapist - LiveKit Service")
    logger.info("=" * 60)
    logger.info(f"Persona: {persona.display_name}")
    logger.info(f"Session limit: {persona.session_limit_minutes} minutes")
    logger.info(f"Voice mode: {'Fixed (' + fixed_voice_gender + ')' if fixed_voice_gender else 'Random'}")
    logger.info("=" * 60)

    # Run the LiveKit worker
    run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    main()

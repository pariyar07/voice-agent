"""Twilio service entrypoint for the AI Therapist."""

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
logger = logging.getLogger("ai-therapist-twilio")


def main():
    """Start the Twilio voice service."""
    import uvicorn

    from src.core.persona import Persona
    from src.core.agent import TherapistAgent
    from src.core.services import AzureOpenAIService, ElevenLabsService, DeepgramService
    from src.channels.twilio.server import create_app

    # Load configuration
    persona_path = os.getenv("PERSONA_PATH", "config/personas/therapist.yaml")
    port = int(os.getenv("TWILIO_PORT", "8000"))
    host = os.getenv("TWILIO_HOST", "0.0.0.0")

    logger.info(f"Loading persona from: {persona_path}")

    # Initialize persona
    persona = Persona.from_yaml(persona_path)
    logger.info(f"Loaded persona: {persona.display_name}")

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

    # Create FastAPI app
    app = create_app(therapist)

    # Print startup info
    logger.info("=" * 60)
    logger.info("AI Therapist - Twilio Service")
    logger.info("=" * 60)
    logger.info(f"Persona: {persona.display_name}")
    logger.info(f"Voices: {', '.join(persona.voices.keys())}")
    logger.info(f"Session limit: {persona.session_limit_minutes} minutes")
    logger.info(f"Server: http://{host}:{port}")
    logger.info("")
    logger.info("Endpoints:")
    logger.info(f"  POST /voice/incoming  - Twilio incoming call webhook")
    logger.info(f"  WS   /media/stream    - Twilio media stream WebSocket")
    logger.info(f"  GET  /health          - Health check")
    logger.info("")
    logger.info("Configure Twilio webhook to: https://<your-ngrok-url>/voice/incoming")
    logger.info("=" * 60)

    # Run server
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
    )


if __name__ == "__main__":
    main()

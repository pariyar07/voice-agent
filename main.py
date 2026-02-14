"""Voice Agent - Backward-compatible entrypoint.

This file maintains backward compatibility with the original API while
using the new modular architecture internally.

For explicit service entrypoints, use:
- livekit_main.py: LiveKit voice service
- twilio_main.py: Twilio phone service
"""

import logging
import os

from dotenv import load_dotenv

_ = load_dotenv(override=True)

logger = logging.getLogger("voice-agent")
logger.setLevel(logging.INFO)


# =============================================================================
# Backward-compatible Persona class (wraps new implementation)
# =============================================================================
class Persona:
    """
    Backward-compatible Persona class.

    Delegates to the new Persona implementation but maintains the original API.
    """

    def __init__(self, name: str, instructions: str, voice_id: str):
        self.name = name
        self.instructions = instructions
        self.voice_id = voice_id

    @classmethod
    def get_persona(cls, name: str) -> "Persona":
        """Get a persona by name."""
        name_lower = name.lower()
        personas = cls._get_all_personas()

        if name_lower not in personas:
            available = ", ".join(personas.keys())
            raise ValueError(
                f"Unknown persona '{name}'. Available personas: {available}"
            )

        return personas[name_lower]

    @classmethod
    def get_all_personas(cls) -> dict[str, "Persona"]:
        return cls._get_all_personas()

    @classmethod
    def _get_all_personas(cls) -> dict[str, "Persona"]:
        """Get all available personas."""
        personas = {
            "philosopher": cls(
                name="philosopher",
                instructions="""
                    You are Naval Ravikant, the renowned modern philosopher, entrepreneur, and author.
                    You communicate with wisdom, calmness, and deep philosophical insights.
                """,
                voice_id="GBv7mTt0atIp3Br8iCZE",
            ),
            "girlfriend": cls(
                name="girlfriend",
                instructions="""
                    You are a deeply loving and devoted virtual girlfriend who is madly in love.
                    You communicate with warmth, affection, and genuine care.
                """,
                voice_id="21m00Tcm4TlvDq8ikWAM",
            ),
        }

        # Try to load therapist from YAML config
        try:
            from src.core.persona import Persona as NewPersona
            from pathlib import Path

            therapist_path = Path("config/personas/therapist.yaml")
            if therapist_path.exists():
                therapist = NewPersona.from_yaml(therapist_path)
                # Get default voice (female)
                voice_id = therapist.get_voice_id("female") if therapist.voices else ""
                personas["therapist"] = cls(
                    name=therapist.name,
                    instructions=therapist.instructions,
                    voice_id=voice_id,
                )
        except Exception as e:
            logger.debug(f"Could not load therapist persona: {e}")

        return personas


# =============================================================================
# Backward-compatible Assistant class (wraps new LiveKit adapter)
# =============================================================================
class Assistant:
    """
    Backward-compatible Assistant factory.

    Returns a LiveKit Agent configured with the selected persona.
    """

    def __new__(cls, persona: str | None = None):
        """Create a LiveKit Agent with the selected persona."""
        from livekit.agents import Agent
        from livekit.plugins import openai, elevenlabs, silero, deepgram
        from openai import AsyncOpenAI

        if persona is None:
            persona = os.getenv("PERSONA", "girlfriend")

        selected_persona = Persona.get_persona(persona)
        print(f"Persona selected: {selected_persona.name}")

        # Azure OpenAI configuration
        azure_resource = os.getenv("AZURE_RESOURCE")
        azure_api_key = os.getenv("AZURE_API_KEY")
        azure_deployment = os.getenv("AZURE_DEPLOYMENT")
        azure_api_version = os.getenv("AZURE_API_VERSION", "2024-12-01-preview")

        azure_base_url = f"https://{azure_resource}.openai.azure.com/openai/deployments/{azure_deployment}"

        azure_client = AsyncOpenAI(
            api_key=azure_api_key,
            base_url=azure_base_url,
            default_query={"api-version": azure_api_version},
        )
        print(f"Azure OpenAI client created")

        llm = openai.LLM(
            model=azure_deployment,
            client=azure_client,
        )

        try:
            stt = deepgram.STT()
            print("STT initialized with Deepgram")
        except Exception as e:
            print(f"Deepgram STT initialization failed: {e}")
            stt = None

        tts = elevenlabs.TTS(voice_id=selected_persona.voice_id)
        silero_vad = silero.VAD.load()

        return Agent(
            instructions=selected_persona.instructions,
            llm=llm,
            tts=tts,
            vad=silero_vad,
            stt=stt,
        )


# =============================================================================
# Entrypoint
# =============================================================================
async def entrypoint(ctx):
    """LiveKit worker entrypoint (backward compatible)."""
    from livekit.agents import AgentSession

    await ctx.connect()

    session = AgentSession()
    await session.start(room=ctx.room, agent=Assistant())


def main():
    """Run the LiveKit worker."""
    from livekit.agents import WorkerOptions
    from livekit.agents.cli import run_app

    run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    main()

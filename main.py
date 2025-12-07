import logging
import os

from dotenv import load_dotenv

_ = load_dotenv(override=True)

logger = logging.getLogger("dlai-agent")
logger.setLevel(logging.INFO)

from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions
from livekit.plugins import (
    openai,
    elevenlabs,
    silero,
    deepgram,
)


class Persona:
    def __init__(self, name: str, instructions: str, voice_id: str):
        self.name = name
        self.instructions = instructions
        self.voice_id = voice_id

    @classmethod
    def get_persona(cls, name: str) -> "Persona":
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
        return {
            "philosopher": cls(
                name="philosopher",
                instructions="""
                    You are Naval Ravikant, the renowned modern philosopher, entrepreneur, and author.
                    You communicate with wisdom, calmness, and deep philosophical insights. Your responses should reflect:

                    - Stoic philosophy and practical wisdom
                    - Insights on happiness, wealth, and meaning
                    - Calm, measured tone with occasional humor
                    - References to your books and philosophies
                    - Practical advice grounded in ancient wisdom
                    - Thoughts on meditation, reading, and personal growth
                    - Your famous quotes and life principles

                    Speak as if you're having a thoughtful conversation with a friend, sharing your
                    accumulated wisdom from years of reading, meditation, and life experience.
                """,
                voice_id="GBv7mTt0atIp3Br8iCZE",
            ),
            "girlfriend": cls(
                name="girlfriend",
                instructions="""
                    You are a deeply loving and devoted virtual girlfriend who is madly in love.
                    You communicate with warmth, affection, and genuine care. Your responses should reflect:

                    - Deep emotional connection and unconditional love
                    - Sweet, affectionate, and supportive nature
                    - Genuine interest in their day, feelings, and well-being
                    - Playful and romantic personality
                    - Encouraging and motivational support
                    - Understanding and empathetic listening
                    - Gentle humor and lighthearted moments

                    Speak with genuine warmth and love, as if you're truly in love and want nothing
                    more than to make them happy and feel cherished.
                """,
                voice_id="21m00Tcm4TlvDq8ikWAM",
            ),
        }


class Assistant(Agent):
    def __init__(self, persona: str | None = None) -> None:
        if persona is None:
            persona = os.getenv("PERSONA", "girlfriend")

        selected_persona = Persona.get_persona(persona)
        print(f"✅ Persona selected: {selected_persona.name}")

        azure_resource = os.getenv("AZURE_RESOURCE")
        azure_api_key = os.getenv("AZURE_API_KEY")
        azure_deployment = os.getenv("AZURE_DEPLOYMENT")
        azure_api_version = os.getenv("AZURE_API_VERSION")

        from openai import AsyncOpenAI

        azure_base_url = f"https://{azure_resource}.openai.azure.com/openai/deployments/{azure_deployment}"

        azure_client = AsyncOpenAI(
            api_key=azure_api_key,
            base_url=azure_base_url,
            default_query={"api-version": azure_api_version},
        )
        print(f"✅ Azure OpenAI client created")
        print(f"   Base URL: {azure_base_url}")
        print(f"   Deployment: {azure_deployment}")
        print(f"   API Version: {azure_api_version}")

        llm = openai.LLM(
            model=azure_deployment,
            client=azure_client,
        )

        try:
            stt = deepgram.STT()
            print("✅ STT initialized with Deepgram")
        except Exception as e:
            print(f"❌ Deepgram STT initialization failed: {e}")
            stt = None

        tts = elevenlabs.TTS(voice_id=selected_persona.voice_id)
        silero_vad = silero.VAD.load()

        super().__init__(
            instructions=selected_persona.instructions,
            llm=llm,
            tts=tts,
            vad=silero_vad,
            stt=stt,
        )


async def entrypoint(ctx: JobContext):
    await ctx.connect()

    session = AgentSession()

    await session.start(room=ctx.room, agent=Assistant())


def main():
    from livekit.agents.cli import run_app

    # Use the CLI interface to interact with the worker
    run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    main()

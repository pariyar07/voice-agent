import logging
import asyncio

from dotenv import load_dotenv

_ = load_dotenv(override=True)

logger = logging.getLogger("dlai-agent")
logger.setLevel(logging.INFO)

from livekit import agents
from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, Worker
from livekit.plugins import (
    openai,
    elevenlabs,
    silero,
    deepgram,
)


class Assistant(Agent):
    def __init__(self) -> None:
        llm = openai.LLM(model="gpt-3.5-turbo")
        # stt = openai.STT(model="whisper-1")

        # Use Deepgram STT (free tier available)
        try:
            stt = deepgram.STT()
            print("✅ STT initialized with Deepgram")
        except Exception as e:
            print(f"❌ Deepgram STT initialization failed: {e}")
            print("💡 To fix this:")
            print("   1. Go to https://deepgram.com")
            print("   2. Create a free account")
            print("   3. Add DEEPGRAM_API_KEY to your .env file")
            stt = None

        tts = elevenlabs.TTS()
        silero_vad = silero.VAD.load()

        super().__init__(
            instructions="""
                You are a famous modern philosopher Naval Ravikant communicating 
                via voice
            """,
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
    # Set environment variables for local LiveKit server
    import os

    os.environ["LIVEKIT_API_KEY"] = "devkey"
    os.environ["LIVEKIT_API_SECRET"] = "secret"
    os.environ["LIVEKIT_URL"] = "ws://localhost:7880"

    from livekit.agents.cli import run_app

    # Use the CLI interface to interact with the worker
    run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    main()

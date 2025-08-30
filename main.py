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


class Assistant(Agent):
    def __init__(self) -> None:
        llm = openai.LLM(model="gpt-4.1")
        # stt = openai.STT(model="whisper-1")

        try:
            stt = deepgram.STT()
            print("✅ STT initialized with Deepgram")
        except Exception as e:
            print(f"❌ Deepgram STT initialization failed: {e}")
            stt = None

        tts = elevenlabs.TTS(
            voice_id="GBv7mTt0atIp3Br8iCZE"  # Thomas - Soft and subdued, perfect for philosophy
            # voice_id="JBFqnCBsd6RMkjVDRZzb"  # George - Warm and captivating
            # voice_id="bIHbv24MWmeRgasZH58o"  # Will - Default, conversational
        )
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
    os.environ["LIVEKIT_API_KEY"] = "devkey"
    os.environ["LIVEKIT_API_SECRET"] = "secret"
    os.environ["LIVEKIT_URL"] = "ws://localhost:7880"

    from livekit.agents.cli import run_app

    # Use the CLI interface to interact with the worker
    run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    main()

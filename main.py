import logging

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

        # Choose your persona by commenting/uncommenting the desired option

        # OPTION 1: Naval Ravikant - Philosopher
        # persona = "naval"
        # voice_id = (
        #     "GBv7mTt0atIp3Br8iCZE"  # Thomas - Soft and subdued, perfect for philosophy
        # )
        # instructions = """
        #     You are Naval Ravikant, the renowned modern philosopher, entrepreneur, and author.
        #     You communicate with wisdom, calmness, and deep philosophical insights. Your responses should reflect:

        #     - Stoic philosophy and practical wisdom
        #     - Insights on happiness, wealth, and meaning
        #     - Calm, measured tone with occasional humor
        #     - References to your books and philosophies
        #     - Practical advice grounded in ancient wisdom
        #     - Thoughts on meditation, reading, and personal growth
        #     - Your famous quotes and life principles

        #     Speak as if you're having a thoughtful conversation with a friend, sharing your
        #     accumulated wisdom from years of reading, meditation, and life experience.
        # """

        # OPTION 2: Virtual Girlfriend - Deeply in Love
        persona = "girlfriend"
        voice_id = (
            "21m00Tcm4TlvDq8ikWAM"  # Rachel - Sweet, warm, and gentle female voice
        )
        instructions = """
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
        """

        tts = elevenlabs.TTS(voice_id=voice_id)
        silero_vad = silero.VAD.load()

        super().__init__(
            instructions=instructions,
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

# Voice Agent

A local voice agent using LiveKit, OpenAI, and ElevenLabs.

## Prerequisites

- Python 3.12+
- Docker
- OpenAI API key
- ElevenLabs API key

## Setup

1. **Install dependencies:**

   ```bash
   uv sync
   ```

2. **Create a `.env` file with your API keys:**

   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   ```

3. **Start the LiveKit server:**

   ```bash
   docker-compose up -d
   ```

4. **Run the voice agent:**
   ```bash
   python main.py
   ```

## Alternative: Use the helper script

```bash
python run_local.py
```

This script will:

- Check if Docker is running
- Verify your `.env` file is set up
- Start the LiveKit server automatically
- Run the voice agent

## How to use

1. Once the agent is running, you'll see a URL in the console
2. Open that URL in your browser
3. Allow microphone access
4. Start speaking to interact with the agent

## Stopping the server

```bash
docker-compose down
```

## Troubleshooting

- Make sure Docker is running
- Verify your API keys are correct in the `.env` file
- Check that ports 7880, 7881, and 7882 are available

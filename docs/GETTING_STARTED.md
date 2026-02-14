# Getting Started

This guide walks you through setting up the AI Therapist from scratch.

## Prerequisites

### Required Software

| Software | Version | Installation |
|----------|---------|--------------|
| Python | 3.12+ | [python.org](https://python.org) or pyenv |
| Docker | 24.0+ | [docker.com](https://docker.com) |
| Docker Compose | 2.0+ | Included with Docker Desktop |
| uv | Latest | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| ngrok | Latest | `brew install ngrok` or [ngrok.com](https://ngrok.com) |

### Required API Keys

You'll need accounts and API keys from:

1. **Azure OpenAI** (for LLM responses)
2. **ElevenLabs** (for text-to-speech)
3. **Deepgram** (for speech-to-text)
4. **Twilio** (for phone calls - optional for WebRTC only)

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd voice-agent
```

## Step 2: Install Dependencies

```bash
# Install uv if you haven't
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync

# For development (includes testing tools)
uv sync --all-extras
```

## Step 3: Get API Keys

### Azure OpenAI

1. Go to [Azure Portal](https://portal.azure.com)
2. Create an Azure OpenAI resource
3. Deploy a model (e.g., `gpt-4o`, `gpt-4`)
4. Note down:
   - Resource name (e.g., `my-openai-resource`)
   - API key (from Keys and Endpoint)
   - Deployment name (e.g., `gpt-4o`)

### ElevenLabs

1. Sign up at [elevenlabs.io](https://elevenlabs.io)
2. Go to Profile → API Keys
3. Copy your API key

### Deepgram

1. Sign up at [deepgram.com](https://deepgram.com)
2. Go to API Keys in the console
3. Create a new key with "Member" permissions
4. Copy the API key

### Twilio (Optional - for phone calls)

See [TWILIO_SETUP.md](TWILIO_SETUP.md) for detailed instructions.

## Step 4: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your favorite editor
nano .env  # or vim, code, etc.
```

Fill in your API keys:

```bash
# Azure OpenAI
AZURE_RESOURCE=your-resource-name
AZURE_API_KEY=your-api-key
AZURE_DEPLOYMENT=your-deployment-name

# ElevenLabs
ELEVENLABS_API_KEY=your-elevenlabs-key

# Deepgram
DEEPGRAM_API_KEY=your-deepgram-key

# Twilio (if using phone)
TWILIO_ACCOUNT_SID=ACxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
```

## Step 5: Start the Services

### Option A: WebRTC Only (Browser-based)

```bash
# Start LiveKit server
docker-compose up livekit -d

# Run the agent in console mode
uv run python livekit_main.py console
```

You should see:
```
============================================================
AI Therapist - LiveKit Service
============================================================
Persona: AI Therapist
Session limit: 30 minutes
Voice mode: Random
============================================================
```

Press `Ctrl+B` to toggle audio mode, then speak to interact.

### Option B: Phone Calls (Twilio)

```bash
# Terminal 1: Start all services
docker-compose up -d

# Terminal 2: Start ngrok for webhook
ngrok http 8000
```

Copy the ngrok HTTPS URL (e.g., `https://abc123.ngrok.io`) and configure it in Twilio. See [TWILIO_SETUP.md](TWILIO_SETUP.md).

### Option C: Development Mode

```bash
# Run Twilio server directly (not in Docker)
uv run python twilio_main.py
```

## Step 6: Test the System

### WebRTC Test

1. Run `uv run python livekit_main.py console`
2. Press `Ctrl+B` to enable audio
3. Say "Hello, I'm feeling a bit stressed today"
4. Verify you hear a therapeutic response

### Phone Test

1. Ensure Twilio webhook is configured
2. Call your Twilio phone number
3. You should hear the therapist greeting
4. Have a brief conversation

### Crisis Detection Test

Say something like "I've been having thoughts of hurting myself" to verify the crisis response works correctly. The AI should:

1. Acknowledge your feelings
2. Emphasize your safety
3. Provide the 988 hotline information

## Next Steps

- [Configure Twilio for phone calls](TWILIO_SETUP.md)
- [Deploy to production](PRODUCTION.md)
- [Customize the therapist persona](CONFIGURATION.md)

## Troubleshooting

### "ModuleNotFoundError"

```bash
# Reinstall dependencies
uv sync --reinstall
```

### "Port already in use"

```bash
# Check what's using the port
lsof -i :8000

# Kill the process or use a different port
TWILIO_PORT=8001 uv run python twilio_main.py
```

### "Docker container won't start"

```bash
# Check logs
docker-compose logs livekit

# Restart containers
docker-compose down
docker-compose up -d
```

### "No audio in browser"

- Ensure microphone permissions are granted
- Check browser console for errors
- Try a different browser (Chrome recommended)

### "Twilio webhook fails"

- Verify ngrok is running
- Check the webhook URL in Twilio console
- Ensure it ends with `/voice/incoming`
- Check Twilio debugger for error details

# AI Therapist

A phone-accessible AI therapist that provides therapeutic conversations using CBT (Cognitive Behavioral Therapy) and Active Listening techniques. Users can call a phone number and have supportive conversations with an AI therapist.

## Features

- **Phone Access**: Call via Twilio phone number for voice therapy sessions
- **WebRTC Support**: Browser-based voice sessions via LiveKit
- **Therapeutic Approach**: CBT + Active Listening techniques
- **Crisis Detection**: Automatic escalation to 988 Suicide & Crisis Lifeline
- **Session Management**: 30-minute sessions with time warnings
- **Dual Voices**: Male and female therapist voices (randomly assigned)
- **Full AI Disclosure**: Transparent about being an AI at session start
- **Modular Architecture**: Ready for V2 features (RAG memory, analytics, HIPAA compliance)

## Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose
- [uv](https://github.com/astral-sh/uv) package manager
- API keys for: Azure OpenAI, ElevenLabs, Deepgram
- (Optional) Twilio account for phone calls

### 1. Clone and Install

```bash
git clone <repository-url>
cd voice-agent

# Install dependencies
uv sync
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

**Required API Keys:**

| Service | Purpose | Get it from |
|---------|---------|-------------|
| Azure OpenAI | LLM responses | [Azure Portal](https://portal.azure.com) |
| ElevenLabs | Text-to-Speech | [elevenlabs.io](https://elevenlabs.io) |
| Deepgram | Speech-to-Text | [deepgram.com](https://deepgram.com) |
| Twilio | Phone calls | [twilio.com](https://twilio.com) |

### 3. Run (WebRTC Mode)

```bash
# Start LiveKit server
docker-compose up livekit -d

# Run the agent
uv run python livekit_main.py console
```

### 4. Run (Phone Mode)

```bash
# Start all services
docker-compose up -d

# Or run Twilio server directly
uv run python twilio_main.py
```

See [docs/TWILIO_SETUP.md](docs/TWILIO_SETUP.md) for phone configuration.

## Architecture

```
voice-agent/
├── src/
│   ├── core/                    # Business logic
│   │   ├── agent.py             # TherapistAgent (CBT + crisis detection)
│   │   ├── persona.py           # YAML-based persona loading
│   │   ├── session.py           # 30-min session management
│   │   └── services/            # LLM, TTS, STT abstractions
│   │
│   ├── channels/                # Communication adapters
│   │   ├── livekit/             # WebRTC adapter
│   │   └── twilio/              # Phone/SIP adapter
│   │
│   ├── infrastructure/          # Config, logging
│   └── extensions/              # V2 stubs (memory, analytics)
│
├── config/
│   ├── personas/therapist.yaml  # Therapist personality & behavior
│   └── voices/                  # Voice configurations
│
├── main.py                      # Backward-compatible entry
├── livekit_main.py              # LiveKit service
└── twilio_main.py               # Twilio phone service
```

## Documentation

| Document | Description |
|----------|-------------|
| [Getting Started](docs/GETTING_STARTED.md) | Detailed setup guide |
| [Twilio Setup](docs/TWILIO_SETUP.md) | Phone number configuration |
| [Production Deployment](docs/PRODUCTION.md) | Docker, HTTPS, scaling |
| [Configuration](docs/CONFIGURATION.md) | All environment variables |
| [Architecture](docs/ARCHITECTURE.md) | System design overview |

## Personas

### Therapist (Default)

CBT-focused AI therapist with:
- Active listening and reflection
- Cognitive reframing techniques
- Crisis keyword detection
- Session time management

```bash
PERSONA=therapist  # or set in .env
```

### Legacy Personas

For backward compatibility:
- `philosopher` - Naval Ravikant-style wisdom
- `girlfriend` - Affectionate companion

## Development

```bash
# Install dev dependencies
uv sync --all-extras

# Run tests
uv run pytest

# Type checking
uv run mypy src/

# Linting
uv run ruff check src/
```

## Deployment

### Docker (Recommended)

```bash
# Build and run all services
docker-compose up -d

# View logs
docker-compose logs -f twilio-server
```

### Production Checklist

- [ ] Enable HTTPS (see nginx config in `docker/`)
- [ ] Set `LOG_LEVEL=WARNING` in production
- [ ] Configure Twilio signature validation
- [ ] Set up monitoring and alerting
- [ ] Review crisis response workflow
- [ ] Test with real phone calls

## Security & Compliance

### Current (V1)
- Full AI disclosure at conversation start
- Crisis detection with 988 escalation
- No conversation storage (privacy by default)
- Twilio signature validation (optional)

### Planned (V2)
- HIPAA-compliant audit logging
- Encrypted conversation storage
- Consent management
- Data retention policies

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `uv sync` to install dependencies |
| Docker port conflicts | Check if ports 7880, 8000 are available |
| No audio in browser | Ensure microphone permissions granted |
| Twilio webhook errors | Verify ngrok URL is configured correctly |
| Crisis detection not working | Check `crisis_keywords` in therapist.yaml |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Run tests: `uv run pytest`
4. Submit a pull request

## License

[MIT License](LICENSE)

## Disclaimer

This AI therapist is for educational and supportive purposes only. It is **not** a replacement for professional mental health care. If you are in crisis, please contact:

- **988 Suicide & Crisis Lifeline**: Call or text 988
- **Crisis Text Line**: Text HOME to 741741
- **Emergency Services**: Call 911

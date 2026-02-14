# Configuration Reference

Complete reference for all configuration options in the AI Therapist system.

## Environment Variables

### Azure OpenAI (Required)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `AZURE_RESOURCE` | Azure resource name | - | Yes |
| `AZURE_API_KEY` | Azure OpenAI API key | - | Yes |
| `AZURE_DEPLOYMENT` | Model deployment name | - | Yes |
| `AZURE_API_VERSION` | API version | `2024-12-01-preview` | No |

**Example:**
```bash
AZURE_RESOURCE=my-openai-resource
AZURE_API_KEY=abc123...
AZURE_DEPLOYMENT=gpt-4o
AZURE_API_VERSION=2024-12-01-preview
```

### OpenAI (Alternative to Azure)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key | - | If not using Azure |

### ElevenLabs (Required)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ELEVENLABS_API_KEY` | ElevenLabs API key | - | Yes |
| `ELEVENLABS_MODEL_ID` | TTS model | `eleven_turbo_v2_5` | No |

**Available models:**
- `eleven_turbo_v2_5` - Fast, good quality (recommended)
- `eleven_multilingual_v2` - Multi-language support
- `eleven_monolingual_v1` - Original English model

### Deepgram (Required for STT)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DEEPGRAM_API_KEY` | Deepgram API key | - | Yes |
| `DEEPGRAM_MODEL` | STT model | `nova-2` | No |
| `DEEPGRAM_LANGUAGE` | Language code | `en-US` | No |

**Available models:**
- `nova-2` - Latest, best accuracy (recommended)
- `nova` - Previous generation
- `enhanced` - Good balance of speed/accuracy

### Twilio (Required for Phone)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | - | For phone |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token | - | For phone |
| `TWILIO_PHONE_NUMBER` | Your Twilio number | - | For phone |
| `TWILIO_PORT` | Server port | `8000` | No |
| `TWILIO_HOST` | Server host | `0.0.0.0` | No |

### LiveKit (Required for WebRTC)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `LIVEKIT_API_KEY` | LiveKit API key | `devkey` | No |
| `LIVEKIT_API_SECRET` | LiveKit API secret | `secret` | No |
| `LIVEKIT_URL` | LiveKit server URL | `ws://localhost:7880` | No |

### Redis (V2 Features)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` | No |

### Application Settings

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `PERSONA_PATH` | Path to persona YAML | `config/personas/therapist.yaml` | No |
| `DEFAULT_PERSONA` | Default persona name | `therapist` | No |
| `PERSONA` | Active persona (legacy) | `girlfriend` | No |
| `SESSION_TIMEOUT_MINUTES` | Session duration limit | `30` | No |
| `VOICE_GENDER` | Fixed voice gender | Random | No |
| `LOG_LEVEL` | Logging level | `INFO` | No |

**Log levels:** `DEBUG`, `INFO`, `WARNING`, `ERROR`

### V2 Feature Flags

| Variable | Description | Default |
|----------|-------------|---------|
| `ENABLE_MEMORY` | Enable RAG memory | `false` |
| `ENABLE_ANALYTICS` | Enable analytics | `false` |
| `ENABLE_COMPLIANCE_LOGGING` | Enable audit logs | `false` |

## Persona Configuration

Personas are defined in YAML files in `config/personas/`.

### Therapist Persona (`config/personas/therapist.yaml`)

```yaml
name: therapist
display_name: "AI Therapist"

greeting: |
  Hello, and thank you for reaching out...

instructions: |
  You are a compassionate AI therapist...

crisis_keywords:
  - suicide
  - kill myself
  - self-harm
  # ... more keywords

crisis_response: |
  I hear that you're going through something difficult...

wrap_up_message: |
  We're approaching the end of our session...

session_limit_minutes: 30
```

### Creating a Custom Persona

1. Create a new YAML file in `config/personas/`:

```yaml
# config/personas/counselor.yaml
name: counselor
display_name: "Career Counselor"

greeting: |
  Hello! I'm an AI career counselor here to help you
  explore your professional path.

instructions: |
  You are a supportive career counselor who helps users
  explore their career options, discuss job challenges,
  and plan their professional development.

  ## Your Approach
  - Listen actively to career concerns
  - Ask clarifying questions about goals
  - Provide balanced perspectives
  - Encourage self-reflection

  ## Boundaries
  - Don't make specific salary promises
  - Don't guarantee job placement
  - Recommend professional help for serious issues

session_limit_minutes: 30
```

2. Create a matching voice config in `config/voices/`:

```yaml
# config/voices/counselor_voices.yaml
voices:
  male:
    name: "James"
    elevenlabs_voice_id: "pNInz6obpgDQGcFmaJgB"
    settings:
      stability: 0.7
      similarity_boost: 0.75

  female:
    name: "Emma"
    elevenlabs_voice_id: "EXAVITQu4vr4xnSDxMaL"
    settings:
      stability: 0.7
      similarity_boost: 0.75
```

3. Use the new persona:

```bash
PERSONA_PATH=config/personas/counselor.yaml uv run python livekit_main.py console
```

## Voice Configuration

### ElevenLabs Voice IDs

Default voices in `config/voices/therapist_voices.yaml`:

| Gender | Name | Voice ID | Description |
|--------|------|----------|-------------|
| Male | Dr. Michael | `pNInz6obpgDQGcFmaJgB` | Warm, reassuring |
| Female | Dr. Sarah | `EXAVITQu4vr4xnSDxMaL` | Gentle, empathetic |

### Voice Settings

| Setting | Range | Description |
|---------|-------|-------------|
| `stability` | 0.0-1.0 | Higher = more consistent |
| `similarity_boost` | 0.0-1.0 | Higher = more like original |
| `style` | 0.0-1.0 | Expression intensity |
| `use_speaker_boost` | true/false | Clearer audio |

**Recommended for therapy:**
```yaml
stability: 0.75        # Consistent, calm delivery
similarity_boost: 0.75 # Preserve voice character
style: 0.0            # Neutral, not dramatic
use_speaker_boost: true
```

## Session Configuration

### Time Limits

Sessions are limited to prevent excessive API costs and ensure focused conversations.

```yaml
# In persona YAML
session_limit_minutes: 30
```

The system will:
1. Warn at 5 minutes remaining
2. Wrap up at session end
3. Provide a closing message

### Crisis Keywords

Configure crisis detection in persona YAML:

```yaml
crisis_keywords:
  - suicide
  - kill myself
  - end my life
  - self-harm
  - hurt myself
  - don't want to live
  - better off dead
  - want to die
  - no reason to live
```

**Best practices:**
- Include common variations
- Test with sample inputs
- Review false positive rates
- Update based on actual conversations

## Docker Configuration

### docker-compose.yml Services

| Service | Port | Description |
|---------|------|-------------|
| `livekit` | 7880, 7881, 7882/udp | WebRTC server |
| `twilio-server` | 8000 | Twilio webhook server |
| `livekit-worker` | - | LiveKit agent worker |
| `redis` | 6379 | Session storage (V2) |

### Resource Limits

Default limits in docker-compose:
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
```

Adjust based on expected load.

## Nginx Configuration

See `docker/nginx.conf` for:
- HTTPS termination
- WebSocket proxy
- Rate limiting
- Security headers

Key settings:
```nginx
# Rate limiting
limit_req_zone $binary_remote_addr zone=twilio_limit:10m rate=10r/s;

# WebSocket timeout
proxy_read_timeout 86400;  # 24 hours for long sessions
```

## Logging Configuration

### Log Levels

| Level | Use Case |
|-------|----------|
| `DEBUG` | Development, troubleshooting |
| `INFO` | Normal operation (default) |
| `WARNING` | Production |
| `ERROR` | Minimal output |

### Structured Logging

For production, logs are JSON formatted:
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "info",
  "message": "Session started",
  "session_id": "abc123",
  "channel": "twilio"
}
```

## Complete .env Example

```bash
# =============================================================================
# AI Therapist - Production Configuration
# =============================================================================

# Azure OpenAI
AZURE_RESOURCE=my-openai-resource
AZURE_API_KEY=sk-xxxx
AZURE_DEPLOYMENT=gpt-4o
AZURE_API_VERSION=2024-12-01-preview

# ElevenLabs
ELEVENLABS_API_KEY=el-xxxx
ELEVENLABS_MODEL_ID=eleven_turbo_v2_5

# Deepgram
DEEPGRAM_API_KEY=dg-xxxx
DEEPGRAM_MODEL=nova-2

# Twilio
TWILIO_ACCOUNT_SID=ACxxxx
TWILIO_AUTH_TOKEN=xxxx
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
TWILIO_PORT=8000

# LiveKit
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
LIVEKIT_URL=ws://localhost:7880

# Application
PERSONA_PATH=config/personas/therapist.yaml
SESSION_TIMEOUT_MINUTES=30
LOG_LEVEL=WARNING

# Redis
REDIS_URL=redis://localhost:6379

# V2 Features
ENABLE_MEMORY=false
ENABLE_ANALYTICS=false
```

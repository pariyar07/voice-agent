# Architecture Overview

This document describes the system architecture of the AI Therapist.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Communication Layer                              │
│  ┌─────────────────────┐                    ┌─────────────────────┐          │
│  │   Phone (Twilio)    │                    │  Browser (LiveKit)  │          │
│  │   ┌─────────────┐   │                    │  ┌─────────────────┐│          │
│  │   │ PSTN/SIP    │   │                    │  │    WebRTC       ││          │
│  │   └──────┬──────┘   │                    │  └────────┬────────┘│          │
│  │          │          │                    │           │         │          │
│  │   ┌──────▼──────┐   │                    │  ┌────────▼────────┐│          │
│  │   │  WebSocket  │   │                    │  │  LiveKit Server ││          │
│  │   └──────┬──────┘   │                    │  └────────┬────────┘│          │
│  └──────────┼──────────┘                    └───────────┼─────────┘          │
└─────────────┼───────────────────────────────────────────┼────────────────────┘
              │                                           │
              ▼                                           ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Channel Adapters                                 │
│  ┌─────────────────────────────┐       ┌─────────────────────────────┐       │
│  │      TwilioAdapter          │       │      LiveKitAdapter         │       │
│  │  - Audio stream handling    │       │  - WebRTC bridge            │       │
│  │  - mulaw conversion         │       │  - VAD integration          │       │
│  │  - WebSocket management     │       │  - Room management          │       │
│  └──────────────┬──────────────┘       └──────────────┬──────────────┘       │
└─────────────────┼──────────────────────────────────────┼─────────────────────┘
                  │                                      │
                  └──────────────────┬───────────────────┘
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Core Business Logic                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        TherapistAgent                                │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌────────────┐ │    │
│  │  │   Session   │  │   Persona   │  │   Crisis    │  │   Time     │ │    │
│  │  │   Manager   │  │   Config    │  │  Detection  │  │  Manager   │ │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └────────────┘ │    │
│  └──────────────────────────────┬──────────────────────────────────────┘    │
└─────────────────────────────────┼───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Service Abstractions                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │   LLMService    │    │   TTSService    │    │   STTService    │          │
│  │  (Azure OpenAI) │    │  (ElevenLabs)   │    │   (Deepgram)    │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           V2 Extensions (Stubs)                               │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │  MemoryService  │    │AnalyticsService │    │ComplianceService│          │
│  │  (RAG/Storage)  │    │   (Metrics)     │    │  (HIPAA Audit)  │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Design Principles

### 1. Hexagonal Architecture (Ports & Adapters)

The system follows hexagonal architecture:

- **Core**: `TherapistAgent`, `Session`, `Persona` - pure business logic
- **Ports**: `LLMService`, `TTSService`, `STTService` - abstract interfaces
- **Adapters**: `LiveKitAdapter`, `TwilioAdapter` - external integrations

This allows:
- Swapping providers without changing business logic
- Easy testing with mock implementations
- Clear separation of concerns

### 2. Dependency Injection

Services are injected into agents:

```python
therapist = TherapistAgent(
    persona=persona,
    llm=AzureOpenAIService(),   # Could swap to OpenAI, Claude, etc.
    tts=ElevenLabsService(),    # Could swap to Google TTS, etc.
    stt=DeepgramService(),      # Could swap to Whisper, etc.
)
```

### 3. Configuration as Code

Personas and voices are defined in YAML, not code:

```yaml
# config/personas/therapist.yaml
name: therapist
instructions: |
  You are a compassionate AI therapist...
crisis_keywords:
  - suicide
  - self-harm
```

This enables:
- Non-developer configuration
- Version-controlled personality changes
- Easy A/B testing of prompts

## Component Details

### TherapistAgent

The core agent implementing therapeutic conversation logic.

**Responsibilities:**
- Session lifecycle management
- Crisis keyword detection
- Time limit enforcement
- Response generation orchestration

**Key Methods:**
```python
async def on_session_start(session) -> str
async def process_message(session, text) -> str
async def on_session_end(session) -> str | None
```

**Message Processing Flow:**
```
User Message
     │
     ▼
┌─────────────────┐
│ Crisis Check    │──Yes──▶ Crisis Response → 988 Referral
└────────┬────────┘
         │ No
         ▼
┌─────────────────┐
│ Time Warning?   │──Yes──▶ Add time warning to response
└────────┬────────┘
         │ No
         ▼
┌─────────────────┐
│ Time Exceeded?  │──Yes──▶ Wrap-up message
└────────┬────────┘
         │ No
         ▼
┌─────────────────┐
│ Generate LLM    │
│ Response        │
└────────┬────────┘
         │
         ▼
    Response
```

### Session

Tracks state for a single therapy session.

**Fields:**
```python
@dataclass
class Session:
    session_id: str
    channel: Literal["livekit", "twilio"]
    voice_gender: Literal["male", "female"]
    started_at: datetime
    max_duration: timedelta
    history: list[Message]
```

**Key Methods:**
```python
def is_time_exceeded() -> bool
def should_warn_time_limit(warn_at_minutes: int) -> bool
def add_message(role, content) -> None
def get_history_for_llm() -> list[dict]
```

### Persona

Configuration container for agent personality.

**Loaded from YAML with:**
```python
persona = Persona.from_yaml("config/personas/therapist.yaml")
```

**Fields:**
- `instructions` - System prompt for LLM
- `greeting` - Opening message (with AI disclosure)
- `crisis_keywords` - Words triggering crisis response
- `crisis_response` - Message for crisis situations
- `voices` - Male/female voice configurations

### Service Abstractions

#### LLMService

```python
class LLMService(ABC):
    @abstractmethod
    async def generate(messages, system_prompt) -> str: ...

    @abstractmethod
    def get_livekit_llm() -> LiveKitLLM: ...
```

**Implementations:**
- `AzureOpenAIService` - Azure OpenAI (current)
- Future: `OpenAIService`, `ClaudeService`, `LocalLLMService`

#### TTSService

```python
class TTSService(ABC):
    @abstractmethod
    async def synthesize(text, voice_id) -> AsyncIterator[bytes]: ...

    @abstractmethod
    def get_livekit_tts(voice_id) -> LiveKitTTS: ...
```

**Implementations:**
- `ElevenLabsService` - ElevenLabs (current)
- Future: `GoogleTTSService`, `AzureTTSService`

#### STTService

```python
class STTService(ABC):
    @abstractmethod
    async def transcribe(audio_data) -> str: ...

    @abstractmethod
    def get_livekit_stt() -> LiveKitSTT: ...
```

**Implementations:**
- `DeepgramService` - Deepgram (current)
- Future: `WhisperService`, `GoogleSTTService`

## Channel Adapters

### LiveKitAdapter

Bridges `TherapistAgent` to LiveKit's Agent framework.

```python
class LiveKitTherapistAgent(Agent):
    def __init__(self, therapist: TherapistAgent, voice_gender: str):
        # Randomly assign voice if not specified
        self.voice_gender = voice_gender or random.choice(["male", "female"])

        # Configure LiveKit with therapist services
        super().__init__(
            instructions=therapist.persona.instructions,
            llm=therapist.llm.get_livekit_llm(),
            tts=therapist.tts.get_livekit_tts(voice_id),
            stt=therapist.stt.get_livekit_stt(),
            vad=silero.VAD.load(),
        )
```

### TwilioAdapter

Handles Twilio Media Streams for phone calls.

**Flow:**
```
Incoming Call
     │
     ▼
POST /voice/incoming
     │
     ▼
Return TwiML <Connect><Stream>
     │
     ▼
WebSocket /media/stream
     │
     ├──▶ Receive audio chunks (mulaw)
     │         │
     │         ▼
     │    Transcribe (STT)
     │         │
     │         ▼
     │    Process message
     │         │
     │         ▼
     │    Generate response (LLM)
     │         │
     │         ▼
     │    Synthesize audio (TTS)
     │         │
     │         ▼
     └──◀ Send audio chunks (mulaw)
```

## Data Flow

### Voice Conversation Flow

```
┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐
│  User  │───▶│  STT   │───▶│  LLM   │───▶│  TTS   │───▶│  User  │
│ Speaks │    │Deepgram│    │ Azure  │    │Eleven  │    │ Hears  │
└────────┘    └────────┘    │ OpenAI │    │ Labs   │    └────────┘
                            └────────┘    └────────┘
                                 │
                                 ▼
                         ┌─────────────┐
                         │  Session    │
                         │  History    │
                         └─────────────┘
```

### Crisis Detection Flow

```
User Input: "I've been thinking about hurting myself"
     │
     ▼
┌─────────────────────────────────────┐
│ Crisis Keyword Match                 │
│ "hurt myself" matches "hurt myself" │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│ Return Crisis Response               │
│ - Acknowledge feelings               │
│ - Emphasize safety                   │
│ - Provide 988 hotline                │
└─────────────────────────────────────┘
```

## V2 Extension Points

### MemoryService

For RAG and conversation persistence:

```python
class MemoryService(ABC):
    async def store_conversation(user_id, messages) -> None
    async def retrieve_context(user_id, query) -> list[dict]
    async def get_user_summary(user_id) -> str | None
```

**Future implementation:**
- Vector database (Pinecone, Weaviate)
- Conversation summarization
- User profile tracking

### AnalyticsService

For session tracking and insights:

```python
class AnalyticsService(ABC):
    async def track_session_start(session_id, user_id, channel)
    async def track_session_end(session_id, duration, message_count)
    async def track_event(session_id, event_type, data)
```

**Future implementation:**
- Session duration analytics
- Sentiment tracking
- Topic clustering
- Outcome measurement

### ComplianceService

For HIPAA-compliant audit logging:

```python
class ComplianceService(ABC):
    async def log_access(user_id, resource_type, action)
    async def log_consent(user_id, consent_type, granted)
    async def request_data_deletion(user_id, reason)
```

**Future implementation:**
- Encrypted audit logs
- Consent management
- Data retention policies
- GDPR/CCPA compliance

## Scalability Considerations

### Horizontal Scaling

The system is designed for horizontal scaling:

1. **Stateless services**: All state in Redis/database
2. **Session affinity**: WebSocket connections sticky to instance
3. **Shared configuration**: Config files mounted as volumes

### Performance Bottlenecks

| Component | Bottleneck | Mitigation |
|-----------|------------|------------|
| LLM | API latency | Streaming responses |
| TTS | Audio generation | Pre-cache common phrases |
| STT | Transcription | Streaming transcription |
| WebSocket | Connection limits | Multiple instances |

### Recommended Scaling

| Concurrent Users | Instances | Redis | Notes |
|------------------|-----------|-------|-------|
| 1-10 | 1 | Optional | Development |
| 10-50 | 2-3 | Required | Small production |
| 50-200 | 4-6 | Cluster | Medium production |
| 200+ | Auto-scale | Cluster | Large production |

## Security Architecture

### Data Flow Security

```
┌─────────────┐    HTTPS/WSS    ┌─────────────┐
│   Client    │────────────────▶│   Server    │
└─────────────┘                 └─────────────┘
                                      │
                                      │ TLS
                                      ▼
                               ┌─────────────┐
                               │ External    │
                               │ APIs        │
                               └─────────────┘
```

### Sensitive Data Handling

| Data Type | Handling |
|-----------|----------|
| API Keys | Environment variables only |
| User audio | Not stored (V1) |
| Conversations | In-memory only (V1) |
| Phone numbers | Logged without last 4 digits |

## Future Architecture (V2)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Additional Channels                              │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │    WhatsApp     │    │   Mobile App    │    │      Web        │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Enhanced Core                                    │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │  Multi-session  │    │   User Profiles │    │  Appointment    │          │
│  │   Management    │    │     & Auth      │    │   Scheduling    │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Data Layer                                       │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │  Vector Store   │    │   PostgreSQL    │    │     Redis       │          │
│  │   (RAG/Memory)  │    │  (User Data)    │    │   (Sessions)    │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────────┘
```

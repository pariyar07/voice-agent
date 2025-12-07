# Voice Agent

A voice agent using LiveKit, Azure OpenAI (or OpenAI), Deepgram, and ElevenLabs with configurable personas.

## Prerequisites

- Python 3.12+
- Docker
- Docker Compose
- `uv` package manager (install from [uv.pm](https://github.com/astral-sh/uv))
- Azure OpenAI credentials OR OpenAI API key
- ElevenLabs API key
- Deepgram API key (optional, for STT)

## Setup

1. **Install dependencies:**

   ```bash
   uv sync
   ```

2. **Create a `.env` file with your configuration:**

   **For Azure OpenAI:**

   ```bash
   # Azure OpenAI Configuration
   AZURE_RESOURCE=your-azure-resource-name
   AZURE_API_KEY=your_azure_api_key_here
   AZURE_DEPLOYMENT=your-deployment-name
   AZURE_API_VERSION=2024-12-01-preview

   # Persona Selection (optional, defaults to "girlfriend")
   PERSONA=philosopher
   # or
   PERSONA=girlfriend

   # Other API Keys
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   DEEPGRAM_API_KEY=your_deepgram_api_key_here
   ```

   **For OpenAI (if not using Azure):**

   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4o

   # Persona Selection
   PERSONA=philosopher
   # or
   PERSONA=girlfriend

   # Other API Keys
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   DEEPGRAM_API_KEY=your_deepgram_api_key_here
   ```

## Running the Agent

### Quick Start (Recommended)

Use the `start.sh` script which automatically:

- Checks if LiveKit is already running (skips if it is)
- Starts LiveKit server if needed
- Runs the voice agent

```bash
chmod +x start.sh
./start.sh
```

### Manual Start

1. **Start the LiveKit server:**

   ```bash
   docker-compose up -d
   ```

2. **Run the voice agent:**

   ```bash
   uv run python main.py console
   ```

   Or if you prefer to activate the virtual environment manually:

   ```bash
   source .venv/bin/activate
   python main.py console
   ```

## Personas

The agent supports multiple personas that can be configured via environment variable or code:

- **Philosopher** (`philosopher`): Naval Ravikant-inspired persona with wisdom and stoic philosophy
- **Girlfriend** (`girlfriend`): Loving and affectionate virtual girlfriend persona

### Selecting a Persona

**Via environment variable:**

```bash
# In .env file
PERSONA=philosopher
```

**Via code:**

```python
agent = Assistant(persona="girlfriend")
```

If no persona is specified, it defaults to "girlfriend".

## How to Use

1. Run the start script: `./start.sh`
2. The console interface will start
3. Press `[Ctrl+B]` to toggle between Text/Audio mode
4. Start speaking or typing to interact with the agent
5. Press `[Q]` to quit

## Stopping the Server

```bash
docker-compose down
```

## Configuration

### Environment Variables

| Variable             | Description                                    | Required                 | Default              |
| -------------------- | ---------------------------------------------- | ------------------------ | -------------------- |
| `AZURE_RESOURCE`     | Azure OpenAI resource name                     | Yes (if using Azure)     | -                    |
| `AZURE_API_KEY`      | Azure OpenAI API key                           | Yes (if using Azure)     | -                    |
| `AZURE_DEPLOYMENT`   | Azure OpenAI deployment name                   | Yes (if using Azure)     | -                    |
| `AZURE_API_VERSION`  | Azure OpenAI API version                       | No                       | `2024-12-01-preview` |
| `OPENAI_API_KEY`     | OpenAI API key                                 | Yes (if not using Azure) | -                    |
| `OPENAI_MODEL`       | OpenAI model name                              | No                       | `gpt-4o`             |
| `PERSONA`            | Persona to use (`philosopher` or `girlfriend`) | No                       | `girlfriend`         |
| `ELEVENLABS_API_KEY` | ElevenLabs API key for TTS                     | Yes                      | -                    |
| `DEEPGRAM_API_KEY`   | Deepgram API key for STT                       | No                       | -                    |

## Troubleshooting

- **ModuleNotFoundError**: Make sure you've run `uv sync` and are using `uv run` or have activated the virtual environment
- **Docker errors**: Ensure Docker is running and ports 7880, 7881, and 7882 are available
- **API key errors**: Verify your API keys are correct in the `.env` file
- **LiveKit already running**: The `start.sh` script will detect and skip starting LiveKit if it's already running

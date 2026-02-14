# Multi-stage Dockerfile for AI Therapist services
# Supports both LiveKit and Twilio entrypoints

# ============================================
# Base stage - shared dependencies
# ============================================
FROM python:3.12-slim AS base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast package management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files
COPY pyproject.toml .

# Create virtual environment and install dependencies
RUN uv venv /app/.venv && \
    . /app/.venv/bin/activate && \
    uv pip install -e .

# ============================================
# Production stage - Twilio service
# ============================================
FROM base AS twilio

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY twilio_main.py .

# Set environment variables
ENV PYTHONPATH=/app
ENV PATH="/app/.venv/bin:$PATH"

# Expose Twilio webhook port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run Twilio service
CMD ["python", "twilio_main.py"]

# ============================================
# Production stage - LiveKit worker
# ============================================
FROM base AS livekit

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY livekit_main.py .
COPY main.py .

# Set environment variables
ENV PYTHONPATH=/app
ENV PATH="/app/.venv/bin:$PATH"

# Run LiveKit worker
CMD ["python", "livekit_main.py", "start"]

# ============================================
# Development stage - all services
# ============================================
FROM base AS dev

# Install development dependencies
RUN . /app/.venv/bin/activate && \
    uv pip install pytest pytest-asyncio httpx

# Copy all application code
COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV PATH="/app/.venv/bin:$PATH"

# Default to running tests
CMD ["pytest", "-v"]

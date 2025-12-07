#!/bin/bash

# Check if LiveKit container is already running
if docker-compose ps 2>/dev/null | grep -q "livekit.*Up"; then
    echo "✅ LiveKit server is already running, skipping startup..."
else
    echo "🚀 Starting LiveKit server..."
    docker-compose up -d
    
    # Wait for server to be ready
    echo "⏳ Waiting for server to be ready..."
    sleep 3
fi

# Run voice agent using uv (automatically handles virtual environment)
echo "🎤 Starting voice agent..."
uv run python main.py console


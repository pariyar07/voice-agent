# AI Therapist - Development Makefile
# Usage: make <target>

.PHONY: help install dev test lint format typecheck clean docker-up docker-down run-livekit run-twilio

# Default target
help:
	@echo "AI Therapist - Available Commands"
	@echo ""
	@echo "Setup:"
	@echo "  install      Install production dependencies"
	@echo "  dev          Install all dependencies (including dev)"
	@echo ""
	@echo "Development:"
	@echo "  test         Run all tests"
	@echo "  test-cov     Run tests with coverage report"
	@echo "  lint         Run linter (ruff)"
	@echo "  format       Format code (ruff)"
	@echo "  typecheck    Run type checker (mypy)"
	@echo "  check        Run all checks (lint, typecheck, test)"
	@echo ""
	@echo "Run:"
	@echo "  run-livekit  Start LiveKit agent (console mode)"
	@echo "  run-twilio   Start Twilio server"
	@echo ""
	@echo "Docker:"
	@echo "  docker-up    Start all services"
	@echo "  docker-down  Stop all services"
	@echo "  docker-logs  View service logs"
	@echo "  docker-build Build Docker images"
	@echo ""
	@echo "Utilities:"
	@echo "  clean        Remove build artifacts"
	@echo "  env-check    Verify environment variables"

# =============================================================================
# Setup
# =============================================================================

install:
	uv sync

dev:
	uv sync --all-extras

# =============================================================================
# Development
# =============================================================================

test:
	uv run pytest -v

test-cov:
	uv run pytest --cov=src --cov-report=html --cov-report=term

lint:
	uv run ruff check src/ tests/

format:
	uv run ruff format src/ tests/
	uv run ruff check --fix src/ tests/

typecheck:
	uv run mypy src/

check: lint typecheck test
	@echo "All checks passed!"

# =============================================================================
# Run
# =============================================================================

run-livekit:
	uv run python livekit_main.py console

run-twilio:
	uv run python twilio_main.py

run-legacy:
	uv run python main.py console

# =============================================================================
# Docker
# =============================================================================

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-build:
	docker-compose build --no-cache

docker-restart:
	docker-compose down
	docker-compose up -d

# =============================================================================
# Utilities
# =============================================================================

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "Cleaned build artifacts"

env-check:
	@echo "Checking required environment variables..."
	@test -n "$$AZURE_RESOURCE" || (echo "AZURE_RESOURCE not set" && exit 1)
	@test -n "$$AZURE_API_KEY" || (echo "AZURE_API_KEY not set" && exit 1)
	@test -n "$$AZURE_DEPLOYMENT" || (echo "AZURE_DEPLOYMENT not set" && exit 1)
	@test -n "$$ELEVENLABS_API_KEY" || (echo "ELEVENLABS_API_KEY not set" && exit 1)
	@echo "All required variables set!"

# =============================================================================
# Production
# =============================================================================

prod-up:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

prod-down:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

prod-logs:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

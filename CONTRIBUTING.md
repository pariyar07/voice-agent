# Contributing to AI Therapist

Thank you for your interest in contributing! This document provides guidelines and information for contributors.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Remember this project deals with mental health - be mindful of the impact

## Getting Started

### Prerequisites

- Python 3.12+
- uv package manager
- Docker & Docker Compose
- Git

### Development Setup

```bash
# Clone the repository
git clone <repository-url>
cd voice-agent

# Install dependencies (including dev)
uv sync --all-extras

# Copy environment template
cp .env.example .env
# Fill in your API keys

# Run tests
uv run pytest

# Start development server
uv run python livekit_main.py console
```

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### 2. Make Changes

- Follow the existing code style
- Add tests for new functionality
- Update documentation as needed

### 3. Run Quality Checks

```bash
# Format code
uv run ruff format src/

# Lint
uv run ruff check src/

# Type check
uv run mypy src/

# Run tests
uv run pytest -v
```

### 4. Commit Changes

Follow conventional commit format:

```bash
git commit -m "feat: add new feature"
git commit -m "fix: resolve bug in session handling"
git commit -m "docs: update configuration guide"
git commit -m "test: add tests for crisis detection"
```

**Commit types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation
- `test` - Tests
- `refactor` - Code refactoring
- `chore` - Maintenance tasks

### 5. Submit Pull Request

1. Push your branch
2. Create a pull request
3. Fill in the PR template
4. Wait for review

## Code Style

### Python

- Use type hints for all function signatures
- Follow PEP 8 (enforced by ruff)
- Use descriptive variable names
- Add docstrings for public functions

```python
async def process_message(
    self,
    session: Session,
    text: str,
) -> str:
    """
    Process a user message and generate a response.

    Args:
        session: Current therapy session
        text: User's message text

    Returns:
        Agent's response text
    """
    ...
```

### YAML Configuration

- Use descriptive keys
- Add comments for non-obvious settings
- Use `|` for multi-line strings

```yaml
# Good
crisis_keywords:
  - suicide      # Direct mention
  - self-harm    # Self-injury reference

# Avoid
ck:
  - a
  - b
```

## Testing

### Running Tests

```bash
# All tests
uv run pytest

# With coverage
uv run pytest --cov=src

# Specific test file
uv run pytest tests/test_agent.py

# Verbose output
uv run pytest -v
```

### Writing Tests

```python
import pytest
from src.core.agent import TherapistAgent

class TestTherapistAgent:
    @pytest.fixture
    def agent(self, mock_llm, mock_tts, mock_stt, sample_persona):
        return TherapistAgent(
            persona=sample_persona,
            llm=mock_llm,
            tts=mock_tts,
            stt=mock_stt,
        )

    async def test_crisis_detection(self, agent):
        """Test that crisis keywords trigger appropriate response."""
        result = agent._detect_crisis("I want to hurt myself")
        assert result is True

    async def test_session_greeting(self, agent, sample_session):
        """Test that session start returns greeting."""
        greeting = await agent.on_session_start(sample_session)
        assert "AI therapist" in greeting.lower()
```

## Project Structure

```
voice-agent/
├── src/
│   ├── core/           # Business logic (modify carefully)
│   ├── channels/       # Communication adapters
│   ├── infrastructure/ # Config, logging
│   └── extensions/     # V2 features
├── config/             # YAML configurations
├── docs/               # Documentation
├── tests/              # Test files
└── docker/             # Docker configuration
```

## Areas for Contribution

### Good First Issues

- Documentation improvements
- Test coverage expansion
- Error message improvements
- Code comment additions

### Feature Contributions

- New channel adapters (WhatsApp, SMS)
- Additional LLM providers
- V2 extension implementations
- Performance optimizations

### Important Areas

When modifying these areas, please be extra careful:

1. **Crisis Detection** (`src/core/agent.py`)
   - This is safety-critical code
   - Changes require thorough testing
   - Consider false positive/negative rates

2. **Session Management** (`src/core/session.py`)
   - Affects all conversations
   - Time limits are intentional

3. **Persona Configuration** (`config/personas/`)
   - Changes affect therapeutic approach
   - Review with mental health awareness

## Pull Request Guidelines

### Before Submitting

- [ ] All tests pass
- [ ] Code is formatted (`ruff format`)
- [ ] Linting passes (`ruff check`)
- [ ] Type checking passes (`mypy`)
- [ ] Documentation updated if needed
- [ ] No sensitive data in commits

### PR Description

Include:
- What changes were made
- Why the changes were made
- How to test the changes
- Any breaking changes

### Review Process

1. Automated checks run
2. Maintainer reviews code
3. Address feedback
4. Approval and merge

## Questions?

- Open an issue for bugs or features
- Use discussions for questions
- Check existing issues first

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

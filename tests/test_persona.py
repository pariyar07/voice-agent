"""Tests for Persona class."""

import pytest
import tempfile
from pathlib import Path
import yaml

from src.core.persona import Persona, VoiceConfig


class TestPersona:
    """Test suite for Persona class."""

    def test_persona_creation(self):
        """Test basic persona creation."""
        persona = Persona(
            name="test",
            display_name="Test Persona",
            instructions="Test instructions",
            greeting="Hello!",
        )

        assert persona.name == "test"
        assert persona.display_name == "Test Persona"
        assert persona.instructions == "Test instructions"
        assert persona.greeting == "Hello!"

    def test_get_voice_id(self, sample_persona):
        """Test getting voice ID by gender."""
        male_id = sample_persona.get_voice_id("male")
        female_id = sample_persona.get_voice_id("female")

        assert male_id == "test_male_id"
        assert female_id == "test_female_id"

    def test_get_voice_id_invalid_gender(self, sample_persona):
        """Test that invalid gender raises error."""
        with pytest.raises(ValueError) as exc_info:
            sample_persona.get_voice_id("unknown")

        assert "unknown" in str(exc_info.value).lower()

    def test_get_voice_config(self, sample_persona):
        """Test getting full voice configuration."""
        config = sample_persona.get_voice_config("female")

        assert isinstance(config, VoiceConfig)
        assert config.name == "Test Female"
        assert config.elevenlabs_voice_id == "test_female_id"

    def test_from_yaml(self):
        """Test loading persona from YAML file."""
        persona_yaml = """
name: yaml_test
display_name: YAML Test Persona
greeting: Hello from YAML!
instructions: |
  You are a test persona loaded from YAML.
crisis_keywords:
  - test_crisis
crisis_response: Test crisis response
wrap_up_message: Test wrap up
session_limit_minutes: 15
"""
        voices_yaml = """
voices:
  male:
    name: YAML Male
    elevenlabs_voice_id: yaml_male_id
    description: Test male voice
    settings:
      stability: 0.8
      similarity_boost: 0.7
  female:
    name: YAML Female
    elevenlabs_voice_id: yaml_female_id
    description: Test female voice
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create persona file
            persona_path = Path(tmpdir) / "personas" / "test.yaml"
            persona_path.parent.mkdir(parents=True)
            persona_path.write_text(persona_yaml)

            # Create voices file
            voices_path = Path(tmpdir) / "voices" / "yaml_test_voices.yaml"
            voices_path.parent.mkdir(parents=True)
            voices_path.write_text(voices_yaml)

            # Load persona
            persona = Persona.from_yaml(persona_path, voices_path)

            assert persona.name == "yaml_test"
            assert persona.display_name == "YAML Test Persona"
            assert "Hello from YAML" in persona.greeting
            assert persona.session_limit_minutes == 15
            assert "test_crisis" in persona.crisis_keywords
            assert persona.get_voice_id("male") == "yaml_male_id"

    def test_from_dict(self):
        """Test creating persona from dictionary."""
        data = {
            "name": "dict_test",
            "display_name": "Dict Test",
            "instructions": "Test instructions",
            "greeting": "Hello from dict!",
            "session_limit_minutes": 20,
        }

        persona = Persona.from_dict(data)

        assert persona.name == "dict_test"
        assert persona.greeting == "Hello from dict!"
        assert persona.session_limit_minutes == 20


class TestVoiceConfig:
    """Test suite for VoiceConfig class."""

    def test_voice_config_defaults(self):
        """Test VoiceConfig with default values."""
        config = VoiceConfig(
            name="Test Voice",
            elevenlabs_voice_id="test_id",
        )

        assert config.stability == 0.75
        assert config.similarity_boost == 0.75
        assert config.style == 0.0
        assert config.use_speaker_boost is True

    def test_voice_config_custom_settings(self):
        """Test VoiceConfig with custom settings."""
        config = VoiceConfig(
            name="Custom Voice",
            elevenlabs_voice_id="custom_id",
            stability=0.9,
            similarity_boost=0.5,
            style=0.3,
            use_speaker_boost=False,
        )

        assert config.stability == 0.9
        assert config.similarity_boost == 0.5
        assert config.style == 0.3
        assert config.use_speaker_boost is False

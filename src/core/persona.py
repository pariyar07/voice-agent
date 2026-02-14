"""Persona management with YAML configuration support."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import yaml


@dataclass
class VoiceConfig:
    """Voice configuration for a specific gender."""

    name: str
    elevenlabs_voice_id: str
    description: str = ""
    stability: float = 0.75
    similarity_boost: float = 0.75
    style: float = 0.0
    use_speaker_boost: bool = True


@dataclass
class Persona:
    """
    Represents a persona configuration for the AI agent.

    Personas define the agent's personality, instructions, voice options,
    and specialized behaviors like crisis detection.
    """

    name: str
    display_name: str
    instructions: str
    greeting: str
    voices: dict[str, VoiceConfig] = field(default_factory=dict)
    crisis_keywords: list[str] = field(default_factory=list)
    crisis_response: str = ""
    wrap_up_message: str = ""
    session_limit_minutes: int = 30

    def get_voice_id(self, gender: str) -> str:
        """Get ElevenLabs voice ID for the specified gender."""
        if gender not in self.voices:
            available = ", ".join(self.voices.keys())
            raise ValueError(f"Unknown voice gender '{gender}'. Available: {available}")
        return self.voices[gender].elevenlabs_voice_id

    def get_voice_config(self, gender: str) -> VoiceConfig:
        """Get full voice configuration for the specified gender."""
        if gender not in self.voices:
            available = ", ".join(self.voices.keys())
            raise ValueError(f"Unknown voice gender '{gender}'. Available: {available}")
        return self.voices[gender]

    @classmethod
    def from_yaml(cls, persona_path: str | Path, voices_path: str | Path | None = None) -> "Persona":
        """
        Load a persona from YAML configuration files.

        Args:
            persona_path: Path to the persona YAML file
            voices_path: Optional path to the voices YAML file.
                        If not provided, looks for voices in config/voices/

        Returns:
            Configured Persona instance
        """
        persona_path = Path(persona_path)

        with open(persona_path) as f:
            persona_data = yaml.safe_load(f)

        # Load voice configuration
        voices = {}
        if voices_path:
            voices_path = Path(voices_path)
        else:
            # Default: look in config/voices/{persona_name}_voices.yaml
            voices_dir = persona_path.parent.parent / "voices"
            voices_path = voices_dir / f"{persona_data['name']}_voices.yaml"

        if voices_path.exists():
            with open(voices_path) as f:
                voices_data = yaml.safe_load(f)

            for gender, voice_data in voices_data.get("voices", {}).items():
                settings = voice_data.get("settings", {})
                voices[gender] = VoiceConfig(
                    name=voice_data.get("name", gender.capitalize()),
                    elevenlabs_voice_id=voice_data["elevenlabs_voice_id"],
                    description=voice_data.get("description", ""),
                    stability=settings.get("stability", 0.75),
                    similarity_boost=settings.get("similarity_boost", 0.75),
                    style=settings.get("style", 0.0),
                    use_speaker_boost=settings.get("use_speaker_boost", True),
                )

        return cls(
            name=persona_data["name"],
            display_name=persona_data.get("display_name", persona_data["name"]),
            instructions=persona_data.get("instructions", ""),
            greeting=persona_data.get("greeting", "Hello, how can I help you today?"),
            voices=voices,
            crisis_keywords=persona_data.get("crisis_keywords", []),
            crisis_response=persona_data.get("crisis_response", ""),
            wrap_up_message=persona_data.get("wrap_up_message", ""),
            session_limit_minutes=persona_data.get("session_limit_minutes", 30),
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any], voices: dict[str, VoiceConfig] | None = None) -> "Persona":
        """Create a Persona from a dictionary (for backward compatibility)."""
        return cls(
            name=data["name"],
            display_name=data.get("display_name", data["name"]),
            instructions=data.get("instructions", ""),
            greeting=data.get("greeting", "Hello, how can I help you today?"),
            voices=voices or {},
            crisis_keywords=data.get("crisis_keywords", []),
            crisis_response=data.get("crisis_response", ""),
            wrap_up_message=data.get("wrap_up_message", ""),
            session_limit_minutes=data.get("session_limit_minutes", 30),
        )

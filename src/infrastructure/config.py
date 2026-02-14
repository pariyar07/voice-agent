"""Application configuration using Pydantic settings."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    All settings can be overridden via environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Azure OpenAI
    azure_resource: str = ""
    azure_api_key: str = ""
    azure_deployment: str = ""
    azure_api_version: str = "2024-12-01-preview"

    # OpenAI (alternative to Azure)
    openai_api_key: str = ""

    # Twilio
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""
    twilio_port: int = 8000
    twilio_host: str = "0.0.0.0"

    # ElevenLabs
    elevenlabs_api_key: str = ""
    elevenlabs_model_id: str = "eleven_turbo_v2_5"

    # Deepgram
    deepgram_api_key: str = ""
    deepgram_model: str = "nova-2"
    deepgram_language: str = "en-US"

    # LiveKit
    livekit_api_key: str = "devkey"
    livekit_api_secret: str = "secret"
    livekit_url: str = "ws://localhost:7880"

    # Redis (for V2 session storage)
    redis_url: str = "redis://localhost:6379"

    # Application
    persona_path: str = "config/personas/therapist.yaml"
    default_persona: str = "therapist"
    session_timeout_minutes: int = 30
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # Feature flags (V2)
    enable_memory: bool = False
    enable_analytics: bool = False
    enable_compliance_logging: bool = False

    @property
    def azure_base_url(self) -> str:
        """Get the Azure OpenAI base URL."""
        return f"https://{self.azure_resource}.openai.azure.com/openai/deployments/{self.azure_deployment}"

    def validate_azure_config(self) -> bool:
        """Check if Azure OpenAI is properly configured."""
        return all([self.azure_resource, self.azure_api_key, self.azure_deployment])

    def validate_twilio_config(self) -> bool:
        """Check if Twilio is properly configured."""
        return all([self.twilio_account_sid, self.twilio_auth_token])

    def validate_elevenlabs_config(self) -> bool:
        """Check if ElevenLabs is properly configured."""
        return bool(self.elevenlabs_api_key)


@lru_cache
def get_settings() -> Settings:
    """
    Get cached application settings.

    Returns:
        Settings instance (cached for performance)
    """
    return Settings()


def reload_settings() -> Settings:
    """
    Reload settings from environment.

    Call this if environment variables have changed.
    """
    get_settings.cache_clear()
    return get_settings()

"""LLM service abstraction with Azure OpenAI implementation."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from livekit.plugins import openai as livekit_openai


class LLMService(ABC):
    """Abstract base class for LLM services."""

    @abstractmethod
    async def generate(
        self,
        messages: list[dict[str, str]],
        system_prompt: str | None = None,
    ) -> str:
        """
        Generate a response from the LLM.

        Args:
            messages: Conversation history in OpenAI format
            system_prompt: Optional system prompt to prepend

        Returns:
            Generated response text
        """
        pass

    @abstractmethod
    def get_livekit_llm(self) -> "livekit_openai.LLM":
        """Get a LiveKit-compatible LLM instance."""
        pass


class AzureOpenAIService(LLMService):
    """Azure OpenAI LLM implementation."""

    def __init__(
        self,
        resource: str,
        api_key: str,
        deployment: str,
        api_version: str = "2024-12-01-preview",
    ):
        """
        Initialize Azure OpenAI service.

        Args:
            resource: Azure resource name
            api_key: Azure API key
            deployment: Model deployment name
            api_version: API version string
        """
        self.resource = resource
        self.api_key = api_key
        self.deployment = deployment
        self.api_version = api_version

        self._base_url = f"https://{resource}.openai.azure.com/openai/deployments/{deployment}"
        self._client: "AsyncOpenAI | None" = None
        self._livekit_llm: "livekit_openai.LLM | None" = None

    def _get_client(self) -> "AsyncOpenAI":
        """Lazily initialize the OpenAI client."""
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self._base_url,
                default_query={"api-version": self.api_version},
            )
        return self._client

    async def generate(
        self,
        messages: list[dict[str, str]],
        system_prompt: str | None = None,
    ) -> str:
        """Generate a response using Azure OpenAI."""
        client = self._get_client()

        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)

        response = await client.chat.completions.create(
            model=self.deployment,
            messages=full_messages,
        )

        return response.choices[0].message.content or ""

    def get_livekit_llm(self) -> "livekit_openai.LLM":
        """Get a LiveKit-compatible LLM instance."""
        if self._livekit_llm is None:
            from livekit.plugins import openai as livekit_openai

            self._livekit_llm = livekit_openai.LLM(
                model=self.deployment,
                client=self._get_client(),
            )
        return self._livekit_llm

    @classmethod
    def from_env(cls) -> "AzureOpenAIService":
        """Create service from environment variables."""
        import os

        return cls(
            resource=os.environ["AZURE_RESOURCE"],
            api_key=os.environ["AZURE_API_KEY"],
            deployment=os.environ["AZURE_DEPLOYMENT"],
            api_version=os.getenv("AZURE_API_VERSION", "2024-12-01-preview"),
        )

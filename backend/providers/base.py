"""Common provider interface for LangChain-backed model execution."""

from dataclasses import dataclass
from typing import Protocol

from langchain_core.language_models.chat_models import BaseChatModel


@dataclass(frozen=True)
class ProviderResult:
    model_name: str
    output_text: str
    response_time_ms: int
    error: str | None = None


class LLMProvider(Protocol):
    name: str

    def get_chat_model(self, temperature: float, max_tokens: int) -> BaseChatModel: ...

    async def run(
        self,
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult: ...

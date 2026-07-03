import logging
import os
import time

from langchain_core.messages import HumanMessage, SystemMessage

from providers.base import ProviderResult
from services.llm_factory import get_llm

logger = logging.getLogger(__name__)


class CohereProvider:
    name = "cohere"

    def get_chat_model(self, temperature: float, max_tokens: int):
        return get_llm(self.name, temperature, max_tokens)

    async def run(
        self,
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        model_id = os.getenv("COHERE_MODEL", "command-r7b-12-2024")
        llm = self.get_chat_model(temperature, max_tokens)
        start = time.perf_counter()
        try:
            response = await llm.ainvoke(
                [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=human_prompt),
                ]
            )
            content = response.content
            text = content if isinstance(content, str) else str(content)
        except Exception as exc:
            logger.error("Cohere provider failed (model=%s): %s", model_id, exc)
            return ProviderResult(
                model_name=self.name,
                output_text="",
                response_time_ms=int((time.perf_counter() - start) * 1000),
                error=str(exc),
            )

        return ProviderResult(
            model_name=self.name,
            output_text=text,
            response_time_ms=int((time.perf_counter() - start) * 1000),
        )

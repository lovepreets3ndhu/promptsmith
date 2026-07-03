import logging
import os

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_cohere import ChatCohere
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

logger = logging.getLogger(__name__)

DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash-lite"
DEFAULT_COHERE_MODEL = "command-r7b-12-2024"


def get_llm(
    provider_name: str,
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> BaseChatModel:
    """Return a configured LangChain chat model for the given provider."""
    if provider_name == "groq":
        return ChatGroq(
            model=os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL),
            temperature=temperature,
            max_tokens=max_tokens,
        )
    if provider_name == "gemini":
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set")
        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL),
            google_api_key=api_key,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )
    if provider_name == "cohere":
        api_key = os.environ.get("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY is not set")
        return ChatCohere(
            model=os.getenv("COHERE_MODEL", DEFAULT_COHERE_MODEL),
            cohere_api_key=api_key,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    raise ValueError(f"Unsupported provider: {provider_name}")

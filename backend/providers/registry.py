from providers.cohere_provider import CohereProvider
from providers.gemini_provider import GeminiProvider
from providers.groq_provider import GroqProvider

PROVIDER_REGISTRY: dict[str, GroqProvider | GeminiProvider | CohereProvider] = {
    "groq": GroqProvider(),
    "gemini": GeminiProvider(),
    "cohere": CohereProvider(),
}


def get_provider(name: str):
    provider = PROVIDER_REGISTRY.get(name)
    if provider is None:
        raise ValueError(f"Unsupported provider: {name}")
    return provider

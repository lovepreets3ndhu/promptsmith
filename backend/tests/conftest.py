"""Shared pytest fixtures for Promptsmith backend tests."""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator, Callable
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Environment must be set before importing application modules.
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("GROQ_API_KEY", "test-groq-key")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")
os.environ.setdefault("COHERE_API_KEY", "test-cohere-key")
os.environ.setdefault("ALLOWED_ORIGIN", "http://localhost:5173")

from main import app  # noqa: E402
from models.database import Base, get_session  # noqa: E402
from providers.base import ProviderResult  # noqa: E402

MOCK_SCORER_RESULT: dict[str, float | str] = {
    "relevance": 8.0,
    "clarity": 7.5,
    "completeness": 8.5,
    "overall": 8.0,
    "judge_model": "gemini-1.5-flash",
}

GRAPH_SCORE_BREAKDOWN: dict[str, float] = {
    "relevance": 8.0,
    "clarity": 7.5,
    "completeness": 8.5,
}


@pytest.fixture
def sample_prompt_payload() -> dict[str, str]:
    return {
        "name": "Support Bot",
        "category": "support",
        "description": "Customer support assistant",
        "system_prompt": "You are a {{role}} assistant for {{company}}.",
        "human_prompt": "Help {{customer}} with their {{issue}}.",
    }


@pytest.fixture
def provider_calls() -> list[dict[str, str]]:
    return []


@pytest.fixture
def mock_groq_service(
    mocker: pytest.MockFixture,
    provider_calls: list[dict[str, str]],
) -> Callable[..., Any]:
    """Mock groq execution (maps to GroqProvider.run)."""

    async def run_groq(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        provider_calls.append(
            {
                "model": "groq",
                "system_prompt": system_prompt,
                "human_prompt": human_prompt,
                "temperature": str(temperature),
                "max_tokens": str(max_tokens),
            }
        )
        return ProviderResult(
            model_name="groq",
            output_text="Groq mock response for testing.",
            response_time_ms=42,
        )

    return mocker.patch(
        "providers.groq_provider.GroqProvider.run",
        side_effect=run_groq,
    )


@pytest.fixture
def mock_gemini_service(
    mocker: pytest.MockFixture,
    provider_calls: list[dict[str, str]],
) -> Callable[..., Any]:
    """Mock gemini execution (maps to GeminiProvider.run)."""

    async def run_gemini(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        provider_calls.append(
            {
                "model": "gemini",
                "system_prompt": system_prompt,
                "human_prompt": human_prompt,
                "temperature": str(temperature),
                "max_tokens": str(max_tokens),
            }
        )
        return ProviderResult(
            model_name="gemini",
            output_text="Gemini mock response for testing.",
            response_time_ms=55,
        )

    return mocker.patch(
        "providers.gemini_provider.GeminiProvider.run",
        side_effect=run_gemini,
    )


@pytest.fixture
def mock_cohere_service(
    mocker: pytest.MockFixture,
    provider_calls: list[dict[str, str]],
) -> Callable[..., Any]:
    """Mock cohere execution (maps to CohereProvider.run)."""

    async def run_cohere(
        system_prompt: str,
        human_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        provider_calls.append(
            {
                "model": "cohere",
                "system_prompt": system_prompt,
                "human_prompt": human_prompt,
                "temperature": str(temperature),
                "max_tokens": str(max_tokens),
            }
        )
        return ProviderResult(
            model_name="cohere",
            output_text="Cohere mock response for testing.",
            response_time_ms=63,
        )

    return mocker.patch(
        "providers.cohere_provider.CohereProvider.run",
        side_effect=run_cohere,
    )


@pytest.fixture
def mock_scorer_service(mocker: pytest.MockFixture) -> Any:
    """Mock DeepEval scoring — prevents real judge API calls."""

    async def _router_score_output(
        output_text: str,
        system_prompt: str,
        human_prompt: str,
        model_name: str,
    ) -> dict[str, float | str]:
        return dict(MOCK_SCORER_RESULT)

    async def _graph_score_output(
        output_text: str,
        original_prompt: str,
    ) -> dict[str, float]:
        return dict(GRAPH_SCORE_BREAKDOWN)

    router_mock = mocker.patch(
        "routers.runs.score_output",
        side_effect=_router_score_output,
    )
    mocker.patch(
        "graph.nodes.score_output",
        side_effect=_graph_score_output,
    )
    mocker.patch(
        "services.scoring.score_output",
        side_effect=_graph_score_output,
    )
    return router_mock


@pytest.fixture
def mock_all_providers(
    mock_groq_service: Callable[..., Any],
    mock_gemini_service: Callable[..., Any],
    mock_cohere_service: Callable[..., Any],
) -> None:
    """Ensure all provider mocks are active."""


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Fresh in-memory SQLite database per test function."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(
    db_session: AsyncSession,
    mock_all_providers: None,
    mock_scorer_service: Callable[..., Any],
) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client wired to the FastAPI app with test DB."""

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def created_prompt(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> dict[str, Any]:
    response = await client.post("/api/prompts", json=sample_prompt_payload)
    assert response.status_code == 201
    return response.json()


@pytest_asyncio.fixture
async def sample_run_payload(created_prompt: dict[str, Any]) -> dict[str, Any]:
    prompt = created_prompt["prompt"]
    version = created_prompt["version"]
    return {
        "prompt_id": prompt["id"],
        "version_id": version["id"],
        "system_prompt": version["system_prompt"],
        "human_prompt": version["human_prompt"],
        "variable_values": {
            "role": "helpful",
            "company": "Promptsmith",
            "customer": "Alice",
            "issue": "billing",
        },
        "models": ["groq"],
        "temperature": 0.7,
        "max_tokens": 512,
    }

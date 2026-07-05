"""Export snippet API tests."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_export_snippet_valid_body_returns_200(client: AsyncClient) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "You are a {{role}}.",
            "human_prompt": "Help {{name}}.",
            "variable_values": {"role": "bot", "name": "Alice"},
        },
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_export_snippet_response_keys(client: AsyncClient) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "System",
            "human_prompt": "Human",
            "variable_values": {},
        },
    )
    data = response.json()
    assert set(data.keys()) == {"python", "typescript", "curl"}


@pytest.mark.asyncio
async def test_export_substitutes_variables_in_all_formats(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "Role: {{role}}",
            "human_prompt": "User: {{name}}",
            "variable_values": {"role": "assistant", "name": "Bob"},
        },
    )
    data = response.json()
    for snippet in data.values():
        assert "{{role}}" not in snippet
        assert "{{name}}" not in snippet
        assert "assistant" in snippet
        assert "Bob" in snippet


@pytest.mark.asyncio
async def test_export_unresolved_variables_keeps_placeholders(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "Hello {{missing}}",
            "human_prompt": "Question",
            "variable_values": {},
        },
    )
    assert response.status_code == 200
    assert "{{missing}}" in response.json()["python"]


@pytest.mark.asyncio
async def test_export_groq_model_in_python_snippet(client: AsyncClient) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "System",
            "human_prompt": "Human",
            "model": "llama3-70b-8192",
            "variable_values": {},
        },
    )
    python_snippet = response.json()["python"]
    assert "from groq import Groq" in python_snippet
    assert "llama3-70b-8192" in python_snippet


@pytest.mark.asyncio
async def test_export_gemini_model_id_appears_in_python_snippet(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/export/snippet",
        json={
            "system_prompt": "System",
            "human_prompt": "Human",
            "model": "gemini-1.5-flash",
            "variable_values": {},
        },
    )
    python_snippet = response.json()["python"]
    assert "gemini-1.5-flash" in python_snippet
    assert "from groq import Groq" in python_snippet

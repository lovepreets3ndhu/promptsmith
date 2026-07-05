"""Prompt CRUD and version history API tests."""

from __future__ import annotations

from typing import Any

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_prompt_valid_returns_201(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> None:
    response = await client.post("/api/prompts", json=sample_prompt_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["prompt"]["name"] == sample_prompt_payload["name"]
    assert data["prompt"]["category"] == sample_prompt_payload["category"]
    assert "id" in data["prompt"]
    assert "version" in data


@pytest.mark.asyncio
async def test_created_prompt_has_version_number_one(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    assert created_prompt["version"]["version_number"] == 1


@pytest.mark.asyncio
async def test_create_prompt_without_name_returns_422(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> None:
    payload = {k: v for k, v in sample_prompt_payload.items() if k != "name"}
    response = await client.post("/api/prompts", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_prompt_without_system_prompt_returns_422(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> None:
    payload = {**sample_prompt_payload, "system_prompt": None}
    response = await client.post("/api/prompts", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_prompt_without_human_prompt_returns_422(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> None:
    payload = {k: v for k, v in sample_prompt_payload.items() if k != "human_prompt"}
    response = await client.post("/api/prompts", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_prompts_empty(client: AsyncClient) -> None:
    response = await client.get("/api/prompts")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_prompts_after_create(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    response = await client.get("/api/prompts")
    assert response.status_code == 200
    prompts = response.json()
    assert len(prompts) == 1
    assert prompts[0]["id"] == created_prompt["prompt"]["id"]


@pytest.mark.asyncio
async def test_get_prompt_by_id(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    response = await client.get(f"/api/prompts/{prompt_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["prompt"]["id"] == prompt_id
    assert data["latest_version"]["version_number"] == 1


@pytest.mark.asyncio
async def test_get_nonexistent_prompt_returns_404(client: AsyncClient) -> None:
    response = await client.get("/api/prompts/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_save_version_increments_version_number(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    response = await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={
            "system_prompt": "Updated system prompt.",
            "human_prompt": "Updated human prompt.",
        },
    )
    assert response.status_code == 200
    assert response.json()["version"]["version_number"] == 2


@pytest.mark.asyncio
async def test_save_version_with_tag(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    response = await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={
            "system_prompt": "Tagged system.",
            "human_prompt": "Tagged human.",
            "tag": "stable",
        },
    )
    assert response.status_code == 200
    assert response.json()["version"]["tag"] == "stable"


@pytest.mark.asyncio
async def test_versions_list_after_two_saves(
    client: AsyncClient,
    created_prompt: dict[str, Any],
    sample_prompt_payload: dict[str, str],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    v1_system = created_prompt["version"]["system_prompt"]
    v1_human = created_prompt["version"]["human_prompt"]

    await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={
            "system_prompt": "Version two system.",
            "human_prompt": "Version two human.",
            "tag": "draft",
        },
    )

    response = await client.get(f"/api/prompts/{prompt_id}/versions")
    assert response.status_code == 200
    versions = response.json()
    assert len(versions) == 2

    version_one = next(v for v in versions if v["version_number"] == 1)
    assert version_one["system_prompt"] == v1_system
    assert version_one["human_prompt"] == v1_human


@pytest.mark.asyncio
async def test_restore_version_one_content_available_after_version_two(
    client: AsyncClient,
    created_prompt: dict[str, Any],
    sample_prompt_payload: dict[str, str],
) -> None:
    """Backend exposes v1 content via versions list for editor restore."""
    prompt_id = created_prompt["prompt"]["id"]
    original_system = sample_prompt_payload["system_prompt"]
    original_human = sample_prompt_payload["human_prompt"]

    await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={
            "system_prompt": "Completely different system.",
            "human_prompt": "Completely different human.",
        },
    )

    versions_response = await client.get(f"/api/prompts/{prompt_id}/versions")
    version_one = next(
        v for v in versions_response.json() if v["version_number"] == 1
    )
    assert version_one["system_prompt"] == original_system
    assert version_one["human_prompt"] == original_human


@pytest.mark.asyncio
async def test_delete_prompt_returns_204(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    response = await client.delete(f"/api/prompts/{prompt_id}")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_get_deleted_prompt_returns_404(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    await client.delete(f"/api/prompts/{prompt_id}")
    response = await client.get(f"/api/prompts/{prompt_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_prompt_returns_404(client: AsyncClient) -> None:
    response = await client.delete("/api/prompts/does-not-exist")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_prompt_empty_name_returns_422(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
) -> None:
    payload = {**sample_prompt_payload, "name": "   "}
    response = await client.post("/api/prompts", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_duplicate_prompt_name_returns_422(
    client: AsyncClient,
    sample_prompt_payload: dict[str, str],
    created_prompt: dict[str, Any],
) -> None:
    response = await client.post("/api/prompts", json=sample_prompt_payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_save_version_nonexistent_prompt_returns_404(
    client: AsyncClient,
) -> None:
    response = await client.put(
        "/api/prompts/missing-id/versions",
        json={"system_prompt": "s", "human_prompt": "h"},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_versions_nonexistent_prompt_returns_404(
    client: AsyncClient,
) -> None:
    response = await client.get("/api/prompts/missing-id/versions")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_save_version_empty_human_prompt_returns_422(
    client: AsyncClient,
    created_prompt: dict[str, Any],
) -> None:
    prompt_id = created_prompt["prompt"]["id"]
    response = await client.put(
        f"/api/prompts/{prompt_id}/versions",
        json={"system_prompt": "system", "human_prompt": "   "},
    )
    assert response.status_code == 422

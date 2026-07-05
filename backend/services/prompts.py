import re
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.database import Prompt, PromptVersion, Run
from services.database import extract_variables

_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_]\w*$")


class PromptValidationError(ValueError):
    def __init__(self, field: str, message: str) -> None:
        self.field = field
        self.message = message
        super().__init__(message)


def validate_prompt_name(name: str) -> str:
    trimmed = name.strip()
    if not trimmed:
        raise PromptValidationError("name", "Prompt name is required")
    return trimmed


def validate_category(category: str | None) -> str:
    if category is None:
        return ""
    return category.strip()


def validate_variables(variables: list[str]) -> list[str]:
    unique: list[str] = []
    seen: set[str] = set()
    for var in variables:
        if var in seen:
            continue
        if not _IDENTIFIER_PATTERN.match(var):
            continue
        seen.add(var)
        unique.append(var)
    return unique


def validate_human_prompt(human_prompt: str) -> str:
    trimmed = human_prompt.strip()
    if not trimmed:
        raise PromptValidationError("human_prompt", "Human prompt is required")
    return human_prompt


def validate_system_prompt(system_prompt: str) -> str:
    trimmed = system_prompt.strip()
    if not trimmed:
        raise PromptValidationError("system_prompt", "System prompt is required")
    return system_prompt


def _prompt_to_dict(prompt: Prompt) -> dict[str, object]:
    return {
        "id": prompt.id,
        "name": prompt.name,
        "category": prompt.category,
        "description": prompt.description,
        "created_at": prompt.created_at.isoformat(),
        "updated_at": prompt.updated_at.isoformat(),
    }


def _version_to_dict(version: PromptVersion) -> dict[str, object]:
    return {
        "id": version.id,
        "prompt_id": version.prompt_id,
        "version_number": version.version_number,
        "tag": version.tag,
        "system_prompt": version.system_prompt,
        "human_prompt": version.human_prompt,
        "variables": version.variables,
        "created_at": version.created_at.isoformat(),
    }


async def _name_exists(
    session: AsyncSession,
    name: str,
    exclude_id: str | None = None,
) -> bool:
    query = select(Prompt).where(func.lower(Prompt.name) == name.lower())
    if exclude_id:
        query = query.where(Prompt.id != exclude_id)
    result = await session.execute(query)
    return result.scalar_one_or_none() is not None


async def create_prompt(
    session: AsyncSession,
    name: str,
    category: str,
    description: str,
    system_prompt: str,
    human_prompt: str,
) -> dict[str, object]:
    validated_name = validate_prompt_name(name)
    validated_category = validate_category(category)
    validate_human_prompt(human_prompt)
    validate_system_prompt(system_prompt)

    if await _name_exists(session, validated_name):
        raise PromptValidationError("name", "A prompt with this name already exists")

    variables = validate_variables(
        extract_variables(system_prompt, human_prompt)
    )

    prompt = Prompt(
        name=validated_name,
        category=validated_category,
        description=description.strip(),
    )
    session.add(prompt)
    await session.flush()

    version = PromptVersion(
        prompt_id=prompt.id,
        version_number=1,
        tag="",
        system_prompt=system_prompt,
        human_prompt=human_prompt,
        variables=variables,
    )
    session.add(version)
    await session.commit()
    await session.refresh(prompt)
    await session.refresh(version)

    return {
        "prompt": _prompt_to_dict(prompt),
        "version": _version_to_dict(version),
    }


async def get_all_prompts(session: AsyncSession) -> list[dict[str, object]]:
    result = await session.execute(
        select(Prompt).order_by(Prompt.updated_at.desc())
    )
    prompts = result.scalars().all()
    return [_prompt_to_dict(p) for p in prompts]


async def get_prompt_with_latest(
    session: AsyncSession,
    prompt_id: str,
) -> dict[str, object]:
    result = await session.execute(
        select(Prompt)
        .options(selectinload(Prompt.versions))
        .where(Prompt.id == prompt_id)
    )
    prompt = result.scalar_one_or_none()
    if prompt is None:
        raise PromptValidationError("id", "Prompt not found")

    latest = max(prompt.versions, key=lambda v: v.version_number, default=None)
    if latest is None:
        raise PromptValidationError("id", "Prompt has no versions")

    return {
        "prompt": _prompt_to_dict(prompt),
        "latest_version": _version_to_dict(latest),
    }


async def get_versions(
    session: AsyncSession,
    prompt_id: str,
) -> list[dict[str, object]]:
    prompt_result = await session.execute(
        select(Prompt).where(Prompt.id == prompt_id)
    )
    if prompt_result.scalar_one_or_none() is None:
        raise PromptValidationError("id", "Prompt not found")

    result = await session.execute(
        select(PromptVersion)
        .where(PromptVersion.prompt_id == prompt_id)
        .order_by(PromptVersion.version_number.desc())
    )
    versions = result.scalars().all()
    return [_version_to_dict(v) for v in versions]


async def save_version(
    session: AsyncSession,
    prompt_id: str,
    system_prompt: str,
    human_prompt: str,
    tag: str = "",
) -> dict[str, object]:
    validate_human_prompt(human_prompt)
    validate_system_prompt(system_prompt)

    result = await session.execute(select(Prompt).where(Prompt.id == prompt_id))
    prompt = result.scalar_one_or_none()
    if prompt is None:
        raise PromptValidationError("id", "Prompt not found")

    version_result = await session.execute(
        select(PromptVersion)
        .where(PromptVersion.prompt_id == prompt_id)
        .order_by(PromptVersion.version_number.desc())
        .limit(1)
    )
    latest = version_result.scalar_one_or_none()
    next_number = 1 if latest is None else latest.version_number + 1

    variables = validate_variables(
        extract_variables(system_prompt, human_prompt)
    )

    version = PromptVersion(
        prompt_id=prompt_id,
        version_number=next_number,
        tag=tag.strip(),
        system_prompt=system_prompt,
        human_prompt=human_prompt,
        variables=variables,
    )
    session.add(version)
    prompt.updated_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(version)

    return {
        "prompt": _prompt_to_dict(prompt),
        "version": _version_to_dict(version),
    }


async def delete_prompt(session: AsyncSession, prompt_id: str) -> None:
    result = await session.execute(
        select(Prompt)
        .options(
            selectinload(Prompt.versions),
            selectinload(Prompt.runs).selectinload(Run.outputs),
        )
        .where(Prompt.id == prompt_id)
    )
    prompt = result.scalar_one_or_none()
    if prompt is None:
        raise PromptValidationError("id", "Prompt not found")

    await session.delete(prompt)
    await session.commit()


async def update_version_tag(
    session: AsyncSession,
    prompt_id: str,
    version_id: str,
    tag: str,
) -> dict[str, object]:
    result = await session.execute(
        select(PromptVersion).where(
            PromptVersion.id == version_id,
            PromptVersion.prompt_id == prompt_id,
        )
    )
    version = result.scalar_one_or_none()
    if version is None:
        raise PromptValidationError("id", "Version not found")

    version.tag = tag.strip()
    await session.commit()
    await session.refresh(version)
    return _version_to_dict(version)

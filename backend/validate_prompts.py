"""Prompt CRUD validation tests."""

from __future__ import annotations

import asyncio
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(__file__))


async def test_prompt_crud() -> None:
    from sqlalchemy import event
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from models.database import Base, _enable_sqlite_foreign_keys, init_db
    from services.prompts import (
        PromptValidationError,
        create_prompt,
        delete_prompt,
        get_all_prompts,
        get_prompt_with_latest,
        save_version,
    )

    db_url = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(db_url, echo=False)
    event.listen(engine.sync_engine, "connect", _enable_sqlite_foreign_keys)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        created = await create_prompt(
            session=session,
            name="Test Prompt",
            category="demo",
            description="",
            system_prompt="You are {{role}}.",
            human_prompt="Hello {{name}}!",
        )
        prompt_id = str(created["prompt"]["id"])
        assert created["version"]["version_number"] == 1
        assert set(created["version"]["variables"]) == {"role", "name"}

        detail = await get_prompt_with_latest(session, prompt_id)
        assert detail["latest_version"]["human_prompt"] == "Hello {{name}}!"

        saved = await save_version(
            session=session,
            prompt_id=prompt_id,
            system_prompt="You are {{role}}.",
            human_prompt="Hi {{name}}, welcome!",
        )
        assert saved["version"]["version_number"] == 2

        all_prompts = await get_all_prompts(session)
        assert len(all_prompts) == 1

        try:
            await create_prompt(
                session=session,
                name="test prompt",
                category="",
                description="",
                system_prompt="",
                human_prompt="Hello",
            )
            raise AssertionError("Expected duplicate name error")
        except PromptValidationError as exc:
            assert exc.field == "name"

        try:
            await create_prompt(
                session=session,
                name="Empty Human",
                category="",
                description="",
                system_prompt="",
                human_prompt="   ",
            )
            raise AssertionError("Expected human prompt error")
        except PromptValidationError as exc:
            assert exc.field == "human_prompt"

        await delete_prompt(session, prompt_id)
        all_after = await get_all_prompts(session)
        assert len(all_after) == 0

    await engine.dispose()
    print("PASS: prompt CRUD")


async def main() -> None:
    await test_prompt_crud()
    print("\nPrompt validation passed.")


if __name__ == "__main__":
    asyncio.run(main())

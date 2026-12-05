from __future__ import annotations

from collections.abc import AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import StaticPool

from backend.app.config import get_settings


class Base(DeclarativeBase):
    pass


def _build_engine(database_url: str) -> AsyncEngine:
    connect_args: dict = {}
    kwargs: dict = {"echo": False, "future": True}

    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        if ":memory:" in database_url:
            kwargs["poolclass"] = StaticPool

    return create_async_engine(database_url, connect_args=connect_args, **kwargs)


_settings = get_settings()
engine: AsyncEngine = _build_engine(_settings.database_url)
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db(target_engine: AsyncEngine | None = None) -> None:
    eng = target_engine or engine
    # Import models so metadata is populated before create_all
    from backend.app import models  # noqa: F401

    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Safe lightweight additive column migration for existing SQLite databases
        if eng.url.drivername.startswith("sqlite"):
            cols = await conn.execute(text("PRAGMA table_info(subscriptions)"))
            col_names = {row[1] for row in cols.fetchall()}
            if "source" not in col_names:
                await conn.execute(
                    text("ALTER TABLE subscriptions ADD COLUMN source VARCHAR(24) DEFAULT 'free'")
                )
            u_cols = await conn.execute(text("PRAGMA table_info(users)"))
            u_names = {row[1] for row in u_cols.fetchall()}
            if "timezone_updated_at" not in u_names:
                await conn.execute(
                    text("ALTER TABLE users ADD COLUMN timezone_updated_at DATETIME")
                )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()

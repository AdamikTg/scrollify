from __future__ import annotations

from collections.abc import AsyncGenerator
from sqlalchemy import event, text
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

    eng = create_async_engine(database_url, connect_args=connect_args, **kwargs)
    if database_url.startswith("sqlite") and ":memory:" not in database_url:
        @event.listens_for(eng.sync_engine, "connect")
        def _set_sqlite_pragmas(dbapi_conn, _conn_record):
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA synchronous=NORMAL")
            cur.execute("PRAGMA temp_store=MEMORY")
            cur.execute("PRAGMA cache_size=-16000")
            cur.close()
    return eng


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
            wm_cols = await conn.execute(text("PRAGMA table_info(user_word_mastery)"))
            wm_names = {row[1] for row in wm_cols.fetchall()}
            if "contexts_json" not in wm_names:
                await conn.execute(
                    text("ALTER TABLE user_word_mastery ADD COLUMN contexts_json JSON DEFAULT '[]'")
                )
            # Composite indexes for fast per-user direction lookups
            for idx_sql in (
                "CREATE INDEX IF NOT EXISTS idx_mat_prog_user_dir ON material_progress (user_id, direction)",
                "CREATE INDEX IF NOT EXISTS idx_saved_user_dir ON saved_materials (user_id, direction)",
                "CREATE INDEX IF NOT EXISTS idx_lesson_prog_user_dir ON lesson_progress (user_id, direction)",
                "CREATE INDEX IF NOT EXISTS idx_word_mastery_user_dir ON user_word_mastery (user_id, direction)",
                "CREATE INDEX IF NOT EXISTS idx_grammar_mastery_user_dir ON user_grammar_mastery (user_id, direction)",
                "CREATE INDEX IF NOT EXISTS idx_mistakes_user_dir_res ON learning_mistakes (user_id, direction, resolved)",
            ):
                await conn.execute(text(idx_sql))

            # Clean up any legacy orphaned child rows left before PRAGMA foreign_keys=ON
            tbl_rows = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
            for (tbl_name,) in tbl_rows.fetchall():
                if tbl_name == "users" or tbl_name.startswith("sqlite_"):
                    continue
                tcols = await conn.execute(text(f"PRAGMA table_info({tbl_name})"))
                if any(r[1] == "user_id" for r in tcols.fetchall()):
                    await conn.execute(
                        text(f"DELETE FROM {tbl_name} WHERE user_id NOT IN (SELECT id FROM users)")
                    )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]
CONTENT_DIR = ROOT_DIR / "content"
FRONTEND_DIR = ROOT_DIR / "frontend"
ASSETS_DIR = ROOT_DIR / "assets"
TTS_CACHE_DIR = ROOT_DIR / "backend" / "cache" / "tts"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "production"
    dev_mode: bool = False
    allow_test_stars_purchase: bool = False
    enable_image_quiz_cards: bool = False

    database_url: str = f"sqlite+aiosqlite:///{(ROOT_DIR / 'scrollify.db').as_posix()}"

    bot_token: str = ""
    bot_username: str = "ScrollifyBot"
    webapp_url: str = "http://127.0.0.1:8000"
    admin_telegram_ids: str = "7842359858"

    elevenlabs_api_key: str = ""
    elevenlabs_voice_en: str = "21m00Tcm4TlvDq8ikWAM"
    elevenlabs_voice_ru: str = "EXAVITQu4vr4xnSDxMaL"
    elevenlabs_model: str = "eleven_multilingual_v2"

    host: str = "127.0.0.1"
    port: int = 8000

    init_data_max_age_seconds: int = 86400 * 7

    @property
    def admin_id_set(self) -> set[int]:
        ids: set[int] = set()
        for part in (self.admin_telegram_ids or "").split(","):
            raw = part.strip()
            if raw.isdigit():
                ids.add(int(raw))
        return ids


@lru_cache
def get_settings() -> Settings:
    return Settings()

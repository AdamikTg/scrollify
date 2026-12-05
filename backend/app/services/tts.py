from __future__ import annotations

import hashlib
from pathlib import Path
import httpx

from backend.app.config import TTS_CACHE_DIR, get_settings


def _cache_path(lang: str, text: str) -> Path:
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{lang}:{text.strip().lower()}".encode("utf-8")).hexdigest()[:24]
    return TTS_CACHE_DIR / f"{lang}_{digest}.mp3"


async def synthesize_or_cache_tts(text: str, lang: str = "en") -> tuple[Path | None, str]:
    """
    Generate speech using ElevenLabs and cache MP3 on disk to avoid repeat paid requests.
    Returns (path, mode) where mode is 'cache', 'elevenlabs', or 'browser_fallback'.
    """
    cleaned = text.strip()
    if not cleaned:
        return None, "browser_fallback"

    lang_key = "ru" if lang.lower().startswith("ru") else "en"
    target_path = _cache_path(lang_key, cleaned)
    if target_path.exists() and target_path.stat().st_size > 256:
        return target_path, "cache"

    settings = get_settings()
    if not settings.elevenlabs_api_key:
        return None, "browser_fallback"

    voice_id = (
        settings.elevenlabs_voice_ru if lang_key == "ru" else settings.elevenlabs_voice_en
    )
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": settings.elevenlabs_api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": cleaned,
        "model_id": settings.elevenlabs_model,
        "voice_settings": {"stability": 0.55, "similarity_boost": 0.75},
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200 and len(resp.content) > 256:
                target_path.write_bytes(resp.content)
                return target_path, "elevenlabs"
    except Exception:
        pass

    return None, "browser_fallback"

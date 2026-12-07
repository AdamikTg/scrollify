from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import parse_qsl, urlparse

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import Settings, get_settings
from backend.app.database import get_db
from backend.app.models import PetState, Subscription, User, utcnow


def sanitize_https_url(url: str | None) -> str | None:
    """Strictly allow only https:// avatar URLs (prevents javascript: / data: XSS injection)."""
    if not url or not isinstance(url, str):
        return None
    cleaned = url.strip()
    if len(cleaned) > 512:
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.netloc:
        return None
    return cleaned


def is_local_loopback(request: Request) -> bool:
    """Return True ONLY for direct local loopback connections without reverse-proxy forwarding headers."""
    if request.headers.get("x-forwarded-for") or request.headers.get("x-real-ip") or request.headers.get("forwarded"):
        return False
    host = request.client.host if request.client else ""
    return host in ("127.0.0.1", "::1", "localhost", "testclient")


@dataclass
class TelegramUserPayload:
    telegram_id: int
    username: str | None
    first_name: str
    last_name: str | None
    avatar_url: str | None
    language_code: str | None = None


def verify_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86400 * 7,
) -> TelegramUserPayload:
    """Verify official Telegram Mini App initData using HMAC-SHA256."""
    if not init_data or not bot_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Telegram initData or bot token.",
        )

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Telegram initData: missing hash.",
        )

    auth_date_raw = pairs.get("auth_date")
    if auth_date_raw:
        try:
            auth_date = int(auth_date_raw)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Telegram auth_date.",
            ) from exc
        if max_age_seconds > 0 and abs(int(time.time()) - auth_date) > max_age_seconds:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Expired Telegram initData.",
            )

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    computed_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData signature verification failed.",
        )

    user_raw = pairs.get("user")
    if not user_raw:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData does not contain user payload.",
        )

    try:
        user_obj = json.loads(user_raw)
        tg_id = int(user_obj["id"])
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed Telegram user payload.",
        ) from exc

    return TelegramUserPayload(
        telegram_id=tg_id,
        username=user_obj.get("username"),
        first_name=(user_obj.get("first_name") or "Learner")[:120],
        last_name=(user_obj.get("last_name") or "")[:120] or None,
        avatar_url=sanitize_https_url(user_obj.get("photo_url")),
        language_code=user_obj.get("language_code"),
    )


async def _generate_unique_scrollify_id(db: AsyncSession) -> str:
    """Generate a unique permanent 7-digit Scrollify ID independent of Telegram ID."""
    for _ in range(30):
        candidate = f"{secrets.randbelow(9_000_000) + 1_000_000}"
        existing = await db.scalar(select(User.id).where(User.scrollify_id == candidate))
        if existing is None:
            return candidate
    raise RuntimeError("Unable to generate unique 7-digit Scrollify ID")


async def get_or_create_user(
    db: AsyncSession,
    payload: TelegramUserPayload,
) -> User:
    result = await db.execute(select(User).where(User.telegram_id == payload.telegram_id))
    user = result.scalar_one_or_none()
    now = utcnow()

    if user is None:
        scrollify_id = await _generate_unique_scrollify_id(db)
        initial_lang = "en" if (payload.language_code or "").lower().startswith("en") else "ru"
        user = User(
            telegram_id=payload.telegram_id,
            scrollify_id=scrollify_id,
            username=payload.username,
            first_name=payload.first_name,
            last_name=payload.last_name,
            avatar_url=payload.avatar_url,
            ui_language=initial_lang,
            created_at=now,
            last_active_at=now,
        )
        db.add(user)
        await db.flush()

        existing_sub = await db.scalar(select(Subscription).where(Subscription.user_id == user.id))
        if existing_sub is None:
            db.add(Subscription(user_id=user.id, status="free"))
        existing_pet = await db.scalar(select(PetState).where(PetState.user_id == user.id))
        if existing_pet is None:
            db.add(PetState(user_id=user.id, stage=1, xp=0, feed_count=0))
        await db.commit()
        await db.refresh(user)
    else:
        changed = False
        if payload.username is not None and user.username != payload.username:
            user.username = payload.username
            changed = True
        if payload.first_name and user.first_name != payload.first_name:
            user.first_name = payload.first_name
            changed = True
        if payload.avatar_url and user.avatar_url != payload.avatar_url:
            user.avatar_url = payload.avatar_url
            changed = True
        user.last_active_at = now
        if changed or True:
            await db.commit()
            await db.refresh(user)

    return user


async def get_current_user(
    request: Request,
    x_telegram_init_data: str | None = Header(default=None, alias="X-Telegram-Init-Data"),
    x_dev_user_id: str | None = Header(default=None, alias="X-Dev-User-Id"),
    x_timezone_offset: int | None = Header(default=None, alias="X-Timezone-Offset"),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    payload: TelegramUserPayload | None = None
    local_dev_allowed = settings.dev_mode and is_local_loopback(request)

    if x_telegram_init_data:
        if settings.bot_token:
            payload = verify_telegram_init_data(
                x_telegram_init_data,
                settings.bot_token,
                settings.init_data_max_age_seconds,
            )
        elif local_dev_allowed:
            pairs = dict(parse_qsl(x_telegram_init_data, keep_blank_values=True))
            if "user" in pairs:
                u = json.loads(pairs["user"])
                payload = TelegramUserPayload(
                    telegram_id=int(u.get("id", 900001)),
                    username=u.get("username", "scrollify_demo"),
                    first_name=(u.get("first_name") or "Alex")[:120],
                    last_name=u.get("last_name"),
                    avatar_url=sanitize_https_url(u.get("photo_url")),
                    language_code=u.get("language_code", "ru"),
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="BOT_TOKEN is not configured on server.",
            )

    if payload is None:
        if local_dev_allowed:
            dev_tg_id = 900001
            if x_dev_user_id:
                try:
                    dev_tg_id = int(x_dev_user_id)
                except ValueError:
                    dev_tg_id = 900001
            payload = TelegramUserPayload(
                telegram_id=dev_tg_id,
                username="scrollify_demo" if dev_tg_id == 900001 else f"learner_{dev_tg_id}",
                first_name="Адам" if dev_tg_id == 900001 else "Learner",
                last_name=None,
                avatar_url=None,
                language_code="ru",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Telegram authentication required.",
            )

    user = await get_or_create_user(db, payload)
    # Anti-timezone-hopping: allow setting timezone initially, then at most once per 24h
    if x_timezone_offset is not None and -720 <= x_timezone_offset <= 840:
        now = utcnow()
        can_update_tz = user.timezone_updated_at is None
        if not can_update_tz and user.timezone_updated_at is not None:
            prev = user.timezone_updated_at
            if prev.tzinfo is None:
                prev = prev.replace(tzinfo=now.tzinfo)
            can_update_tz = (now - prev) >= timedelta(hours=24)
        if can_update_tz and user.timezone_offset_min != x_timezone_offset:
            user.timezone_offset_min = x_timezone_offset
            user.timezone_updated_at = now
            await db.commit()
    return user


def is_admin_user(user: User, settings: Settings | None = None) -> bool:
    """Strictly verify admin privileges server-side by verified Telegram ID."""
    cfg = settings or get_settings()
    return int(user.telegram_id) in cfg.admin_id_set


async def require_admin(
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> User:
    """FastAPI dependency enforcing server-side admin verification on all /api/admin/* endpoints."""
    if not is_admin_user(user, settings):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access denied.",
        )
    return user

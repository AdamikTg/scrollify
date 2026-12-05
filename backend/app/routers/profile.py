from __future__ import annotations

from collections import deque
from datetime import timedelta
import time
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import Settings, get_settings
from backend.app.database import get_db
from backend.app.models import SubscriptionPurchase, User, utcnow
from backend.app.security import get_current_user, is_admin_user, is_local_loopback
from backend.app.services.adaptive import LEVEL_CEFR, get_user_declared_level
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import check_and_unlock_achievements, get_achievements_overview
from backend.app.services.limits import (
    get_limits_snapshot,
    get_or_create_subscription,
    is_premium_active,
)
from backend.app.services.tts import synthesize_or_cache_tts

router = APIRouter(prefix="/api", tags=["profile_subscription_tts"])


class SettingsUpdatePayload(BaseModel):
    theme: str | None = None
    ui_language: str | None = None
    tts_enabled: bool | None = None
    reduced_motion: bool | None = None


class TTSPayload(BaseModel):
    text: str = Field(min_length=1, max_length=240)
    lang: str = Field(default="en", max_length=8)


_TTS_RATE_BUCKETS: dict[int, deque[float]] = {}
_TTS_MAX_PER_MIN = 30


class TestStarsPurchasePayload(BaseModel):
    action: str = "activate"  # "activate" | "expire" (only when allow_test_stars_purchase=true)


@router.get("/profile")
async def get_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    await check_and_unlock_achievements(db, user)
    achievements, stats = await get_achievements_overview(db, user)
    limits = await get_limits_snapshot(db, user)
    eff_level = get_user_declared_level(user, user.direction)
    cefr, label_ru, label_en = LEVEL_CEFR.get(eff_level, LEVEL_CEFR[1])
    await db.commit()

    is_ru = user.ui_language == "ru"
    return {
        "user": {
            "is_admin": is_admin_user(user, settings),
            "scrollify_id": user.scrollify_id,
            "username": user.username,
            "first_name": user.first_name,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "ui_language": user.ui_language,
            "direction": user.direction,
            "theme": user.theme,
            "tts_enabled": user.tts_enabled,
            "reduced_motion": user.reduced_motion,
            "oranges_balance": user.oranges_balance,
            "cefr_label": cefr,
            "level_label": label_ru if is_ru else label_en,
        },
        "limits": limits,
        "stats": stats,
        "achievements": [
            {
                **a,
                "title": a["title_ru"] if is_ru else a["title_en"],
                "description": a["description_ru"] if is_ru else a["description_en"],
            }
            for a in achievements
        ],
    }


@router.patch("/settings")
async def update_settings(
    body: SettingsUpdatePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if body.theme in ("light", "dark"):
        user.theme = body.theme
    if body.ui_language in ("ru", "en"):
        # Switching UI language switches learning direction while keeping both progresses intact!
        user.ui_language = body.ui_language
    if body.tts_enabled is not None:
        user.tts_enabled = body.tts_enabled
    if body.reduced_motion is not None:
        user.reduced_motion = body.reduced_motion
    await db.commit()
    return {
        "ok": True,
        "theme": user.theme,
        "ui_language": user.ui_language,
        "direction": user.direction,
        "tts_enabled": user.tts_enabled,
        "reduced_motion": user.reduced_motion,
    }


@router.post("/profile/retake-diagnostic")
async def retake_diagnostic(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if user.direction == "ru_en":
        user.diagnostic_completed_ru_en = False
    else:
        user.diagnostic_completed_en_ru = False
    await db.commit()
    return {"ok": True}


@router.delete("/account")
async def delete_account(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Permanently delete the user account and all cascaded user records."""
    await db.execute(delete(User).where(User.id == user.id))
    await db.commit()
    return {"ok": True, "deleted": True}


@router.get("/subscription")
async def get_subscription_info(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    limits = await get_limits_snapshot(db, user)
    await db.commit()
    return {
        **limits,
        "renewal_policy_ru": "Разовая оплата 50 Telegram Stars на 30 дней без скрытого автосписания. После окончания срока данные, питомец и сохранения не удаляются.",
        "renewal_policy_en": "One-time 50 Telegram Stars pass for 30 days with no hidden auto-renewal. When it expires, your pet, saves, and progress stay safely stored.",
        "allow_test_stars_purchase": settings.allow_test_stars_purchase,
    }


@router.post("/subscription/create-invoice")
async def create_stars_invoice(
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> dict:
    """Create an official Telegram Stars (XTR) invoice link via Bot API when BOT_TOKEN is configured."""
    sub_cfg = get_content_store().economy.get("subscription", {})
    price_stars = int(sub_cfg.get("price_stars", 50))
    duration_days = int(sub_cfg.get("duration_days", 30))

    if not settings.bot_token:
        return {
            "mode": "sandbox" if settings.allow_test_stars_purchase else "unconfigured",
            "invoice_link": None,
            "price_stars": price_stars,
            "duration_days": duration_days,
        }

    from aiogram import Bot
    from aiogram.types import LabeledPrice

    bot = Bot(token=settings.bot_token)
    try:
        is_ru = user.ui_language == "ru"
        title = "Scrollify Premium (30 дней)" if is_ru else "Scrollify Premium (30 days)"
        desc = (
            "Безлимитная лента, безлимитные сохранения и виртуальная капибара на 30 дней."
            if is_ru
            else "Unlimited feed swipes, unlimited saves, and full access to your virtual capybara for 30 days."
        )
        link = await bot.create_invoice_link(
            title=title,
            description=desc,
            payload=f"scrollify_premium_30d:{user.telegram_id}",
            currency="XTR",
            prices=[LabeledPrice(label=title, amount=price_stars)],
        )
        return {
            "mode": "telegram_stars",
            "invoice_link": link,
            "price_stars": price_stars,
            "duration_days": duration_days,
        }
    finally:
        await bot.session.close()


@router.post("/subscription/test-sandbox")
async def sandbox_subscription_toggle(
    request: Request,
    body: TestStarsPurchasePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    """Safe sandbox endpoint strictly restricted to local loopback in dev mode."""
    if not (settings.allow_test_stars_purchase and is_local_loopback(request)):
        raise HTTPException(status_code=403, detail="Sandbox test billing is restricted to local loopback dev mode.")

    sub_cfg = get_content_store().economy.get("subscription", {})
    price_stars = int(sub_cfg.get("price_stars", 50))
    duration_days = int(sub_cfg.get("duration_days", 30))

    sub = await get_or_create_subscription(db, user)
    now = utcnow()
    if body.action == "expire":
        sub.status = "active"
        sub.expires_at = now - timedelta(minutes=1)
        await is_premium_active(db, user, now)  # triggers graceful expiration preserving all user data
    else:
        charge_id = f"sandbox_xtr_{user.id}_{int(now.timestamp())}"
        sub.status = "active"
        sub.source = "paid"
        sub.stars_paid = price_stars
        sub.telegram_payment_charge_id = charge_id
        sub.started_at = now
        sub.expires_at = now + timedelta(days=duration_days)
        user.paywall_seen = True
        db.add(
            SubscriptionPurchase(
                user_id=user.id,
                plan="premium_30d",
                stars_amount=price_stars,
                duration_days=duration_days,
                telegram_payment_charge_id=charge_id,
                is_sandbox=True,
                created_at=now,
            )
        )

    await db.flush()
    limits = await get_limits_snapshot(db, user)
    await db.commit()
    return {"ok": True, "limits": limits}


@router.post("/tts")
async def text_to_speech(
    body: TTSPayload,
    user: User = Depends(get_current_user),
):
    if not user.tts_enabled:
        return JSONResponse({"mode": "disabled"})

    # Per-user sliding window rate limit to protect ElevenLabs paid TTS quota
    now_ts = time.monotonic()
    bucket = _TTS_RATE_BUCKETS.setdefault(user.id, deque())
    while bucket and (now_ts - bucket[0]) > 60.0:
        bucket.popleft()
    if len(bucket) >= _TTS_MAX_PER_MIN:
        raise HTTPException(status_code=429, detail="TTS rate limit exceeded. Please wait a moment.")
    bucket.append(now_ts)

    audio_path, mode = await synthesize_or_cache_tts(body.text, body.lang)
    if audio_path and audio_path.exists():
        return FileResponse(
            path=audio_path,
            media_type="audio/mpeg",
            headers={"X-TTS-Mode": mode},
        )
    return JSONResponse(
        {
            "mode": "browser_fallback",
            "text": body.text,
            "lang": "ru-RU" if body.lang.lower().startswith("ru") else "en-US",
        }
    )

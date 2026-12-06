from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import Settings, get_settings
from backend.app.database import get_db
from backend.app.models import DiagnosticResult, User
from backend.app.security import get_current_user, is_admin_user
from backend.app.services.adaptive import (
    LEVEL_CEFR,
    build_adaptive_feed,
    get_user_declared_level,
    set_user_declared_level,
)
from backend.app.services.economy import compute_pet_emotion, compute_pet_stage, get_or_create_pet
from backend.app.services.gifts import get_pending_gift, serialize_gift
from backend.app.services.limits import get_limits_snapshot, get_or_create_daily_usage

router = APIRouter(prefix="/api", tags=["bootstrap"])


class OnboardingPayload(BaseModel):
    ui_language: str  # "ru" | "en"
    age_group: str  # "under_14" | "14_17" | "18_24" | "25_34" | "35_44" | "45_plus"
    declared_level: int  # 1..4


class MoodPayload(BaseModel):
    mood: str  # "ideal" | "good" | "tired" | "angry" | "bad" | "skipped"


async def serialize_bootstrap(
    db: AsyncSession,
    user: User,
    settings: Settings,
    include_feed: bool = False,
    feed_limit: int = 12,
) -> dict:
    limits = await get_limits_snapshot(db, user)
    pet = await get_or_create_pet(db, user)
    stage_num, stage_meta, next_stage = compute_pet_stage(pet.xp)
    emotion = compute_pet_emotion(user, pet, mood_today=limits["mood_today"])

    direction = user.direction
    diag_done = (
        user.diagnostic_completed_ru_en
        if direction == "ru_en"
        else user.diagnostic_completed_en_ru
    )
    latest_diag = await db.scalar(
        select(DiagnosticResult)
        .where(
            DiagnosticResult.user_id == user.id,
            DiagnosticResult.direction == direction,
        )
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )
    eff_level = latest_diag.estimated_level if latest_diag else get_user_declared_level(user, direction)
    cefr, label_ru, label_en = LEVEL_CEFR.get(eff_level, LEVEL_CEFR[1])
    pending_gift = await get_pending_gift(db, user)

    initial_feed = None
    ready_for_feed = (
        include_feed
        and user.onboarding_completed
        and diag_done
        and (user.paywall_seen or limits.get("is_premium"))
        and not limits.get("needs_mood_checkin")
        and pending_gift is None
    )
    if ready_for_feed:
        cards = await build_adaptive_feed(
            db=db,
            user=user,
            direction=direction,
            mood_today=limits["mood_today"],
            topic_id=None,
            limit=max(5, min(30, int(feed_limit))),
        )
        saved_pos = 0
        last_card_id = (
            user.feed_last_card_ru_en if direction == "ru_en" else user.feed_last_card_en_ru
        )
        if last_card_id and cards:
            for idx, c in enumerate(cards[:8]):
                if c.get("id") == last_card_id and not c.get("is_mastered"):
                    saved_pos = idx
                    break
        initial_feed = {
            "direction": direction,
            "topic_id": None,
            "resume_index": saved_pos,
            "easing_active": limits["mood_today"] in ("tired", "angry", "bad"),
            "limits": limits,
            "cards": cards,
        }

    await db.commit()

    payload = {
        "user": {
            "id": user.id,
            "telegram_id": user.telegram_id if is_admin_user(user, settings) else None,
            "is_admin": is_admin_user(user, settings),
            "scrollify_id": user.scrollify_id,
            "username": user.username,
            "first_name": user.first_name,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "ui_language": user.ui_language,
            "direction": direction,
            "theme": user.theme,
            "age_group": user.age_group,
            "declared_level": get_user_declared_level(user, direction),
            "effective_level": eff_level,
            "cefr_label": cefr,
            "level_label": label_ru if user.ui_language == "ru" else label_en,
            "tts_enabled": user.tts_enabled,
            "reduced_motion": user.reduced_motion,
            "onboarding_completed": user.onboarding_completed,
            "paywall_seen": user.paywall_seen,
            "diagnostic_completed": diag_done,
            "feed_position": user.feed_position_ru_en if direction == "ru_en" else user.feed_position_en_ru,
            "oranges_balance": user.oranges_balance,
            "current_streak": user.current_streak,
            "max_streak": user.max_streak,
        },
        "limits": limits,
        "pending_gift": serialize_gift(pending_gift) if pending_gift else None,
        "pet_summary": {
            "name": pet.name,
            "stage": stage_num,
            "stage_name": stage_meta.get("name_ru") if user.ui_language == "ru" else stage_meta.get("name_en"),
            "xp": pet.xp,
            "next_stage_xp": next_stage.get("min_xp") if next_stage else None,
            "feed_count": pet.feed_count,
            "emotion": emotion,
        },
        "dev_mode": settings.dev_mode,
        "allow_test_stars_purchase": settings.allow_test_stars_purchase,
    }
    if initial_feed is not None:
        payload["initial_feed"] = initial_feed
    return payload


@router.get("/bootstrap")
async def get_bootstrap(
    include_feed: bool = Query(default=False),
    feed_limit: int = Query(default=12, ge=5, le=30),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    return await serialize_bootstrap(
        db,
        user,
        settings,
        include_feed=include_feed,
        feed_limit=feed_limit,
    )


@router.post("/onboarding")
async def submit_onboarding(
    body: OnboardingPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    lang = "en" if body.ui_language == "en" else "ru"
    user.ui_language = lang
    user.age_group = body.age_group
    direction = "ru_en" if lang == "ru" else "en_ru"
    set_user_declared_level(user, direction, body.declared_level)
    user.onboarding_completed = True
    await db.commit()
    return await serialize_bootstrap(db, user, settings)


@router.post("/paywall/seen")
async def mark_paywall_seen(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    user.paywall_seen = True
    await db.commit()
    return {"ok": True}


@router.post("/mood")
async def submit_mood(
    body: MoodPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    allowed = {"ideal", "good", "tired", "angry", "bad", "skipped"}
    mood = body.mood if body.mood in allowed else "skipped"
    usage = await get_or_create_daily_usage(db, user)
    from backend.app.models import utcnow

    usage.mood = mood
    usage.mood_checked_at = utcnow()
    await db.commit()
    easing = mood in {"tired", "angry", "bad"}
    return {
        "ok": True,
        "mood": mood,
        "easing_active": easing,
    }

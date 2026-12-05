from __future__ import annotations

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import DailyUsage, SavedMaterial, Subscription, User, utcnow
from backend.app.services.content_loader import get_content_store


def user_local_date(user: User, now_utc: datetime | None = None) -> str:
    """Compute YYYY-MM-DD in the user's timezone so daily limits reset at 00:00 local time."""
    now = now_utc or utcnow()
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    tz = timezone(timedelta(minutes=user.timezone_offset_min or 0))
    return now.astimezone(tz).strftime("%Y-%m-%d")


def next_local_midnight_iso(user: User, now_utc: datetime | None = None) -> str:
    now = now_utc or utcnow()
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    tz = timezone(timedelta(minutes=user.timezone_offset_min or 0))
    local_now = now.astimezone(tz)
    next_midnight = (local_now + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    return next_midnight.astimezone(timezone.utc).isoformat()


async def get_or_create_subscription(db: AsyncSession, user: User) -> Subscription:
    sub = await db.scalar(select(Subscription).where(Subscription.user_id == user.id))
    if sub is None:
        sub = Subscription(user_id=user.id, status="free")
        db.add(sub)
        await db.flush()
    return sub


async def is_premium_active(
    db: AsyncSession,
    user: User,
    now_utc: datetime | None = None,
) -> tuple[bool, Subscription]:
    sub = await get_or_create_subscription(db, user)
    now = now_utc or utcnow()
    if sub.status == "active" and sub.expires_at is not None:
        exp = sub.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if exp > now:
            return True, sub
        # Expire gracefully without deleting pet, accessories, saves, or progress
        sub.status = "expired"
        await db.flush()
    return False, sub


async def get_or_create_daily_usage(
    db: AsyncSession,
    user: User,
    now_utc: datetime | None = None,
) -> DailyUsage:
    today = user_local_date(user, now_utc)
    usage = await db.scalar(
        select(DailyUsage).where(
            DailyUsage.user_id == user.id,
            DailyUsage.local_date == today,
        )
    )
    if usage is None:
        usage = DailyUsage(user_id=user.id, local_date=today, swipes_count=0, oranges_earned_today=0)
        db.add(usage)
        await db.flush()
    return usage


async def get_total_saved_count(db: AsyncSession, user: User) -> int:
    count = await db.scalar(
        select(func.count(SavedMaterial.id)).where(SavedMaterial.user_id == user.id)
    )
    return int(count or 0)


async def get_limits_snapshot(
    db: AsyncSession,
    user: User,
    now_utc: datetime | None = None,
) -> dict:
    store = get_content_store()
    sub_cfg = store.economy.get("subscription", {})
    free_swipes = int(sub_cfg.get("free_daily_swipe_limit", 20))
    free_saves = int(sub_cfg.get("free_total_save_limit", 20))

    premium, sub = await is_premium_active(db, user, now_utc)
    usage = await get_or_create_daily_usage(db, user, now_utc)
    total_saved = await get_total_saved_count(db, user)

    return {
        "is_premium": premium,
        "subscription_status": sub.status,
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
        "price_stars": int(sub_cfg.get("price_stars", 50)),
        "duration_days": int(sub_cfg.get("duration_days", 30)),
        "swipes_today": usage.swipes_count,
        "daily_swipe_limit": None if premium else free_swipes,
        "swipes_remaining": None if premium else max(0, free_swipes - usage.swipes_count),
        "swipe_limit_reached": (not premium) and (usage.swipes_count >= free_swipes),
        "swipes_reset_at": next_local_midnight_iso(user, now_utc),
        "saved_total": total_saved,
        "save_limit": None if premium else free_saves,
        "can_save_more": premium or (total_saved < free_saves),
        "pet_unlocked": premium,
        "local_date": usage.local_date,
        "mood_today": usage.mood,
        "needs_mood_checkin": usage.mood is None,
    }

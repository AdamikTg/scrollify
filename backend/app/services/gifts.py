"""
Subscription gifting service.

Designed to be extensible:
  * today only admins can send gifts (gift_type="admin_gift", free, not revenue);
  * later regular users will be able to gift (gift_type="user_gift", paid by sender in Stars) —
    just extend `can_send_gift()` and record `stars_paid_by_sender`; revenue stats will then
    pick up user gifts from `SubscriptionPurchase` rows created by the payment handler,
    while the gift ledger itself stays the single source of truth for gifted periods.
"""
from __future__ import annotations

from datetime import timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import Settings, get_settings
from backend.app.models import SubscriptionGift, User, utcnow
from backend.app.services.limits import get_or_create_subscription, is_premium_active

MIN_GIFT_DAYS = 1
MAX_GIFT_DAYS = 3650


def can_send_gift(sender: User, settings: Settings | None = None) -> bool:
    """Gift-sending policy hook. Currently admins only (by verified Telegram ID)."""
    cfg = settings or get_settings()
    return int(sender.telegram_id) in cfg.admin_id_set


async def grant_subscription_gift(
    db: AsyncSession,
    sender: User,
    recipient: User,
    days: int,
    *,
    gift_type: str = "admin_gift",
    note: str | None = None,
    stars_paid_by_sender: int = 0,
) -> SubscriptionGift:
    if not isinstance(days, int) or days < MIN_GIFT_DAYS or days > MAX_GIFT_DAYS:
        raise HTTPException(status_code=422, detail=f"days must be between {MIN_GIFT_DAYS} and {MAX_GIFT_DAYS}")

    now = utcnow()
    premium, sub = await is_premium_active(db, recipient, now)

    # Stack on top of remaining active time; otherwise start now.
    base = now
    if premium and sub.expires_at is not None:
        exp = sub.expires_at if sub.expires_at.tzinfo else sub.expires_at.replace(tzinfo=timezone.utc)
        base = max(exp, now)
    new_expires = base + timedelta(days=days)

    if not premium:
        sub.started_at = now
        sub.source = "gift"
        sub.plan = f"gift_{days}d"
    sub.status = "active"
    sub.expires_at = new_expires

    gift = SubscriptionGift(
        sender_user_id=sender.id,
        sender_telegram_id=sender.telegram_id,
        sender_username=sender.username,
        sender_display_name=(sender.display_name or "Scrollify")[:128],
        recipient_user_id=recipient.id,
        recipient_telegram_id=recipient.telegram_id,
        days=days,
        gift_type=gift_type,
        stars_paid_by_sender=stars_paid_by_sender,
        note=(note or "").strip()[:240] or None,
        applied_expires_at=new_expires,
        created_at=now,
    )
    db.add(gift)
    await db.flush()
    return gift


async def get_pending_gift(db: AsyncSession, user: User) -> SubscriptionGift | None:
    return await db.scalar(
        select(SubscriptionGift)
        .where(SubscriptionGift.recipient_user_id == user.id, SubscriptionGift.claimed_at.is_(None))
        .order_by(SubscriptionGift.created_at.asc())
        .limit(1)
    )


def serialize_gift(g: SubscriptionGift) -> dict:
    return {
        "id": g.id,
        "days": g.days,
        "gift_type": g.gift_type,
        "sender_username": g.sender_username,
        "sender_display_name": g.sender_display_name,
        "sender_telegram_id": g.sender_telegram_id,
        "recipient_user_id": g.recipient_user_id,
        "recipient_telegram_id": g.recipient_telegram_id,
        "note": g.note,
        "applied_expires_at": g.applied_expires_at.isoformat() if g.applied_expires_at else None,
        "created_at": g.created_at.isoformat() if g.created_at else None,
        "claimed_at": g.claimed_at.isoformat() if g.claimed_at else None,
    }


async def claim_gift(db: AsyncSession, user: User, gift_id: int) -> SubscriptionGift:
    gift = await db.scalar(select(SubscriptionGift).where(SubscriptionGift.id == gift_id))
    if gift is None or gift.recipient_user_id != user.id:
        raise HTTPException(status_code=404, detail="Gift not found.")
    if gift.claimed_at is None:
        gift.claimed_at = utcnow()
        await db.flush()
    return gift


async def ensure_sub_row(db: AsyncSession, user: User) -> None:
    await get_or_create_subscription(db, user)

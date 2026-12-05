"""Recipient-side gift endpoints (pending gift reveal + one-time claim)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import User
from backend.app.security import get_current_user
from backend.app.services.gifts import claim_gift, get_pending_gift, serialize_gift
from backend.app.services.limits import get_limits_snapshot

router = APIRouter(prefix="/api/gifts", tags=["gifts"])


@router.get("/pending")
async def pending_gift(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    gift = await get_pending_gift(db, user)
    return {"gift": serialize_gift(gift) if gift else None}


@router.post("/{gift_id}/claim")
async def claim(
    gift_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    gift = await claim_gift(db, user, gift_id)
    limits = await get_limits_snapshot(db, user)
    await db.commit()
    return {"ok": True, "gift": serialize_gift(gift), "limits": limits}

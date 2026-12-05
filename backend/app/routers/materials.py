from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import SavedMaterial, UniqueSaveHistory, User
from backend.app.security import get_current_user
from backend.app.services.adaptive import compute_topic_map_states
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import check_and_unlock_achievements
from backend.app.services.limits import (
    get_limits_snapshot,
    get_total_saved_count,
    is_premium_active,
)

router = APIRouter(prefix="/api", tags=["materials_saved"])


class ToggleSavePayload(BaseModel):
    material_id: str


@router.get("/materials/map")
async def get_materials_map(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    nodes = await compute_topic_map_states(db, user, direction)
    return {
        "direction": direction,
        "nodes": nodes,
    }


@router.get("/saved")
async def get_saved_topics(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    store = get_content_store()
    rows = (
        await db.scalars(
            select(SavedMaterial)
            .where(
                SavedMaterial.user_id == user.id,
                SavedMaterial.direction == direction,
            )
            .order_by(SavedMaterial.saved_at.desc())
        )
    ).all()

    by_topic: dict[str, list[dict]] = {}
    for r in rows:
        mat = store.material(direction, r.material_id)
        if not mat:
            continue
        by_topic.setdefault(r.topic_id, []).append({**mat, "is_saved": True})

    topic_groups = []
    for tid, cards in by_topic.items():
        t_meta = store.topic(direction, tid) or {
            "id": tid,
            "title_ru": tid,
            "title_en": tid,
            "icon_key": tid,
        }
        topic_groups.append(
            {
                "topic_id": tid,
                "title": t_meta.get("title_ru") if direction == "ru_en" else t_meta.get("title_en"),
                "icon_key": t_meta.get("icon_key", tid),
                "count": len(cards),
                "cards": cards,
            }
        )

    limits = await get_limits_snapshot(db, user)
    await db.commit()
    return {
        "direction": direction,
        "total_in_direction": sum(g["count"] for g in topic_groups),
        "limits": limits,
        "groups": topic_groups,
    }


@router.post("/saved/toggle")
async def toggle_save_material(
    body: ToggleSavePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    store = get_content_store()
    mat = store.material(direction, body.material_id)
    if not mat:
        raise HTTPException(status_code=404, detail="Material not found")

    existing = await db.scalar(
        select(SavedMaterial).where(
            SavedMaterial.user_id == user.id,
            SavedMaterial.direction == direction,
            SavedMaterial.material_id == body.material_id,
        )
    )

    if existing is not None:
        await db.execute(delete(SavedMaterial).where(SavedMaterial.id == existing.id))
        await db.flush()
        limits = await get_limits_snapshot(db, user)
        await db.commit()
        return {
            "saved": False,
            "limit_reached": False,
            "limits": limits,
            "new_achievements": [],
        }

    # Check total save limit for free users (also blocks adding if expired user has >= 20 saved!)
    premium, _ = await is_premium_active(db, user)
    free_save_limit = int(store.economy.get("subscription", {}).get("free_total_save_limit", 20))
    total_saved = await get_total_saved_count(db, user)

    if not premium and total_saved >= free_save_limit:
        limits = await get_limits_snapshot(db, user)
        await db.commit()
        return {
            "saved": False,
            "limit_reached": True,
            "limits": limits,
            "new_achievements": [],
        }

    db.add(
        SavedMaterial(
            user_id=user.id,
            direction=direction,
            material_id=body.material_id,
            topic_id=mat["topic_id"],
        )
    )

    # Track unique lifetime saves so free users can gradually unlock Checkpoint (10) & Bookworm (100)
    seen_hist = await db.scalar(
        select(UniqueSaveHistory.id).where(
            UniqueSaveHistory.user_id == user.id,
            UniqueSaveHistory.direction == direction,
            UniqueSaveHistory.material_id == body.material_id,
        )
    )
    if seen_hist is None:
        db.add(
            UniqueSaveHistory(
                user_id=user.id,
                direction=direction,
                material_id=body.material_id,
            )
        )
        user.total_unique_saves += 1

    await db.flush()
    new_achievements = await check_and_unlock_achievements(db, user)
    limits = await get_limits_snapshot(db, user)
    await db.commit()

    return {
        "saved": True,
        "limit_reached": False,
        "limits": limits,
        "new_achievements": new_achievements,
    }

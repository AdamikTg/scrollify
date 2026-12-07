from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import PetInventory, User, utcnow
from backend.app.security import get_current_user
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import (
    compute_pet_emotion,
    compute_pet_stage,
    get_or_create_pet,
    purchase_shop_item,
    update_pet_equipment,
)
from backend.app.services.limits import get_limits_snapshot, is_premium_active

router = APIRouter(prefix="/api/pet", tags=["pet"])


class PetNamePayload(BaseModel):
    name: str = Field(min_length=1, max_length=32)


class ShopBuyPayload(BaseModel):
    item_id: str


class EquipPayload(BaseModel):
    item_id: str
    equip: bool = True


async def _require_premium(db: AsyncSession, user: User) -> None:
    premium, _ = await is_premium_active(db, user)
    if not premium:
        raise HTTPException(
            status_code=403,
            detail="Scrollify Premium required to access the virtual capybara.",
        )


async def _serialize_pet_full(db: AsyncSession, user: User) -> dict:
    store = get_content_store()
    limits = await get_limits_snapshot(db, user)
    pet = await get_or_create_pet(db, user)
    stage_num, stage_meta, next_stage = compute_pet_stage(pet.xp)
    emotion = compute_pet_emotion(user, pet, mood_today=limits["mood_today"])

    owned_ids = set(
        (
            await db.scalars(
                select(PetInventory.item_id).where(PetInventory.user_id == user.id)
            )
        ).all()
    )

    is_ru = user.ui_language == "ru"
    raw_acc = dict(pet.equipped_accessories_json or {})
    equipped_rug = raw_acc.get("rug") if (raw_acc.get("rug") and store.shop_item(raw_acc["rug"])) else None
    equipped_acc = {
        k: v
        for k, v in raw_acc.items()
        if k not in ("rug", "eyes") and store.shop_item(v) is not None
    }
    equipped_toys = [t for t in list(pet.equipped_toys_json or []) if store.shop_item(t) is not None]

    shop_items = []
    for item in store.economy.get("shop", []):
        iid = item["id"]
        shop_items.append(
            {
                **item,
                "category": item.get("category") or ("rugs" if item.get("type") == "rug" else "accessories"),
                "name": item["name_ru"] if is_ru else item["name_en"],
                "description": item["description_ru"] if is_ru else item["description_en"],
                "owned": iid in owned_ids,
                "equipped": (iid == equipped_rug) or (iid in equipped_acc.values()) or (iid in equipped_toys),
            }
        )

    all_stages = [
        {
            "stage": s["stage"],
            "min_xp": s["min_xp"],
            "name": s["name_ru"] if is_ru else s["name_en"],
            "image": s["image"],
            "unlocked": pet.xp >= int(s["min_xp"]),
        }
        for s in store.economy.get("pet", {}).get("stages", [])
    ]

    return {
        "unlocked": limits["is_premium"],
        "oranges_balance": user.oranges_balance,
        "pet": {
            "name": pet.name,
            "stage": stage_num,
            "stage_name": stage_meta.get("name_ru") if is_ru else stage_meta.get("name_en"),
            "stage_image": stage_meta.get("image"),
            "anchors": stage_meta.get("anchors", {}),
            "xp": pet.xp,
            "current_stage_min_xp": int(stage_meta.get("min_xp", 0)),
            "next_stage_xp": int(next_stage["min_xp"]) if next_stage else None,
            "feed_count": pet.feed_count,
            "emotion": emotion,
            "equipped_accessories": equipped_acc,
            "equipped_toys": equipped_toys,
            "equipped_rug": equipped_rug,
            "max_accessories": int(store.economy.get("pet", {}).get("max_accessories", 3)),
            "max_toys": int(store.economy.get("pet", {}).get("max_toys", 2)),
        },
        "stages": all_stages,
        "shop": shop_items,
        "storage": [it for it in shop_items if it["owned"]],
    }


@router.get("")
async def get_pet(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    data = await _serialize_pet_full(db, user)
    await db.commit()
    return data


@router.post("/name")
async def name_pet(
    body: PetNamePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await _require_premium(db, user)
    pet = await get_or_create_pet(db, user)
    cleaned = body.name.strip()
    if not cleaned:
        raise HTTPException(status_code=400, detail="Pet name cannot be empty")
    pet.name = cleaned
    await db.commit()
    return await _serialize_pet_full(db, user)


@router.post("/interact")
async def pet_capybara(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await _require_premium(db, user)
    pet = await get_or_create_pet(db, user)
    pet.last_petted_at = utcnow()
    await db.commit()
    return {"ok": True, "reaction": "heart_blush", "pet_name": pet.name}


@router.post("/shop/buy")
async def buy_item(
    body: ShopBuyPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await _require_premium(db, user)
    try:
        result = await purchase_shop_item(db, user, body.item_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    await db.commit()
    full = await _serialize_pet_full(db, user)
    return {**full, "purchased": result["item"]["id"]}


@router.post("/equip")
async def equip_item(
    body: EquipPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await _require_premium(db, user)
    try:
        await update_pet_equipment(db, user, body.item_id, body.equip)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    await db.commit()
    return await _serialize_pet_full(db, user)

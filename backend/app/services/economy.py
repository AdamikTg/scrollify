from __future__ import annotations

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import (
    DailyUsage,
    LearningMistake,
    LessonProgress,
    MaterialProgress,
    PetInventory,
    PetState,
    RewardLedger,
    User,
    UserAchievement,
    UserGrammarMastery,
    UserWordMastery,
    utcnow,
)
from backend.app.services.content_loader import get_content_store


def compute_pet_stage(xp: int) -> tuple[int, dict, dict | None]:
    stages = get_content_store().economy.get("pet", {}).get("stages", [])
    current = stages[0] if stages else {"stage": 1, "min_xp": 0, "name_ru": "Малыш", "name_en": "Baby"}
    next_stage = None
    for idx, st in enumerate(stages):
        if xp >= int(st["min_xp"]):
            current = st
            next_stage = stages[idx + 1] if idx + 1 < len(stages) else None
    return int(current["stage"]), current, next_stage


def compute_pet_emotion(
    user: User,
    pet: PetState,
    mood_today: str | None = None,
    just_fed: bool = False,
    now_utc: datetime | None = None,
) -> str:
    """Compute one of 7 capybara emotions: calm, happy, content, sleepy, curious, surprised, sad."""
    now = now_utc or utcnow()
    pet_cfg = get_content_store().economy.get("pet", {})
    sleepy_h = int(pet_cfg.get("sleepy_after_hours", 36))
    sad_h = int(pet_cfg.get("sad_after_hours", 96))

    if just_fed:
        return "happy"

    ref_time = pet.last_fed_at or user.last_active_at or user.created_at
    if ref_time:
        if ref_time.tzinfo is None:
            ref_time = ref_time.replace(tzinfo=timezone.utc)
        hours_away = (now - ref_time).total_seconds() / 3600.0
        if hours_away >= sad_h:
            return "sad"
        if hours_away >= sleepy_h:
            return "sleepy"

    if user.current_streak >= 5:
        return "happy"
    if mood_today in ("tired", "bad"):
        return "calm"
    if pet.feed_count > 0 and pet.last_fed_at:
        lf = pet.last_fed_at.replace(tzinfo=timezone.utc) if pet.last_fed_at.tzinfo is None else pet.last_fed_at
        if (now - lf).total_seconds() < 3600 * 4:
            return "content"
    if pet.xp == 0:
        return "curious"
    return "calm"


async def get_or_create_pet(db: AsyncSession, user: User) -> PetState:
    pet = await db.scalar(select(PetState).where(PetState.user_id == user.id))
    if pet is None:
        pet = PetState(user_id=user.id, stage=1, xp=0, feed_count=0)
        db.add(pet)
        await db.flush()
    return pet


async def award_task_completion(
    db: AsyncSession,
    user: User,
    usage: DailyUsage,
    progress: MaterialProgress,
    hints_used: int,
    first_try: bool,
    is_premium: bool,
    now_utc: datetime | None = None,
) -> dict:
    """
    Server-side anti-abuse reward & auto-feeding engine:
    - Never rewards plain swipes or immediate repeats of the same easy task.
    - Awards full Oranges + XP on first genuine solve, reduced Oranges only after cooldown.
    - Enforces daily Oranges cap from economy.json.
    - Auto-feeds Capybara & advances growth stage (1..8) based on educational XP.
    """
    now = now_utc or utcnow()
    eco = get_content_store().economy
    o_cfg = eco.get("oranges", {})
    p_cfg = eco.get("pet", {})

    cooldown_h = int(o_cfg.get("review_reward_cooldown_hours", 12))
    daily_cap = int(o_cfg.get("daily_max_oranges", 120))

    oranges_awarded = 0
    xp_awarded = 0
    fed = False
    reason = "repeat_cooldown"

    if progress.last_rewarded_at is None:
        # First genuine completion of this task!
        if first_try and hints_used == 0:
            oranges_awarded = int(o_cfg.get("correct_first_try_no_hints", 5))
            xp_awarded = int(p_cfg.get("xp_per_task_first_try", 15))
            reason = "first_solve_clean"
        else:
            oranges_awarded = int(o_cfg.get("correct_with_hints", 2))
            xp_awarded = int(p_cfg.get("xp_per_task_assisted", 8))
            reason = "first_solve_assisted"
        fed = True
    else:
        lr = progress.last_rewarded_at
        if lr.tzinfo is None:
            lr = lr.replace(tzinfo=timezone.utc)
        if (now - lr) >= timedelta(hours=cooldown_h):
            oranges_awarded = int(o_cfg.get("correct_review_after_cooldown", 1))
            xp_awarded = int(p_cfg.get("xp_per_review", 4))
            reason = "spaced_review"
            fed = True

    # Streak milestone bonus (every N correct answers on freshly rewarded solves)
    streak_bonus = 0
    every_n = int(o_cfg.get("streak_bonus_every", 5))
    if fed and every_n > 0 and user.current_streak > 0 and user.current_streak % every_n == 0:
        streak_bonus = int(o_cfg.get("streak_bonus_oranges", 5))
        oranges_awarded += streak_bonus

    # Respect daily cap
    remaining_daily = max(0, daily_cap - usage.oranges_earned_today)
    oranges_awarded = min(oranges_awarded, remaining_daily)

    # Idempotency guard per user + material + hour bucket
    event_key = f"task:{user.id}:{progress.direction}:{progress.material_id}:{now.strftime('%Y%m%d%H')}"
    if fed:
        existing_event = await db.scalar(select(RewardLedger.id).where(RewardLedger.event_key == event_key))
        if existing_event is not None:
            return {
                "oranges_awarded": 0,
                "streak_bonus": 0,
                "xp_awarded": 0,
                "fed": False,
                "stage_up": False,
                "pet_stage": (await get_or_create_pet(db, user)).stage,
                "reason": "idempotent_duplicate",
            }

        progress.last_rewarded_at = now
        if oranges_awarded > 0:
            user.oranges_balance += oranges_awarded
            usage.oranges_earned_today += oranges_awarded

        db.add(
            RewardLedger(
                user_id=user.id,
                event_key=event_key,
                oranges_delta=oranges_awarded,
                reason=reason,
            )
        )

    pet = await get_or_create_pet(db, user)
    old_stage = pet.stage
    stage_up = False
    if fed:
        # Auto-feed happens automatically on valid completed tasks
        # Progress is preserved even if user subscribes later!
        pet.feed_count += 1
        pet.xp += xp_awarded
        pet.last_fed_at = now
        new_stage, _, _ = compute_pet_stage(pet.xp)
        if new_stage > pet.stage:
            pet.stage = new_stage
            stage_up = True

    await db.flush()
    return {
        "oranges_awarded": oranges_awarded,
        "streak_bonus": streak_bonus,
        "xp_awarded": xp_awarded,
        "fed": fed,
        "stage_up": stage_up,
        "old_stage": old_stage,
        "pet_stage": pet.stage,
        "pet_xp": pet.xp,
        "pet_feed_count": pet.feed_count,
        "oranges_balance": user.oranges_balance,
        "is_premium": is_premium,
        "reason": reason,
    }


async def check_and_unlock_achievements(db: AsyncSession, user: User) -> list[dict]:
    """Evaluate all 8 achievements on server and return newly unlocked ones."""
    store = get_content_store()
    definitions = store.economy.get("achievements", [])

    existing_rows = (
        await db.scalars(
            select(UserAchievement.achievement_id).where(UserAchievement.user_id == user.id)
        )
    ).all()
    unlocked_set = set(existing_rows)

    pet = await get_or_create_pet(db, user)

    mastered_words = int(
        (
            await db.scalar(
                select(func.count(MaterialProgress.id)).where(
                    MaterialProgress.user_id == user.id,
                    MaterialProgress.is_mastered.is_(True),
                    MaterialProgress.skill == "vocabulary",
                )
            )
        )
        or 0
    )

    mastered_grammar = int(
        (
            await db.scalar(
                select(func.count(MaterialProgress.id)).where(
                    MaterialProgress.user_id == user.id,
                    MaterialProgress.is_mastered.is_(True),
                    MaterialProgress.skill == "grammar",
                )
            )
        )
        or 0
    )

    metrics = {
        "total_swipes": user.total_swipes,
        "total_unique_saves": user.total_unique_saves,
        "pet_feeds": pet.feed_count,
        "max_streak": user.max_streak,
        "mastered_words": mastered_words,
        "mastered_grammar": mastered_grammar,
    }

    newly_unlocked: list[dict] = []
    for ach in definitions:
        aid = ach["id"]
        if aid in unlocked_set:
            continue
        current_val = metrics.get(ach["metric"], 0)
        if current_val >= int(ach["target"]):
            db.add(UserAchievement(user_id=user.id, achievement_id=aid))
            newly_unlocked.append(
                {
                    **ach,
                    "progress": current_val,
                    "unlocked": True,
                }
            )
    if newly_unlocked:
        await db.flush()
    return newly_unlocked


async def get_achievements_overview(db: AsyncSession, user: User) -> tuple[list[dict], dict]:
    store = get_content_store()
    definitions = store.economy.get("achievements", [])
    pet = await get_or_create_pet(db, user)

    unlocked_rows = (
        await db.execute(
            select(UserAchievement.achievement_id, UserAchievement.unlocked_at).where(
                UserAchievement.user_id == user.id
            )
        )
    ).all()
    unlocked_map = {row[0]: row[1] for row in unlocked_rows}

    mastered_words = int(
        (
            await db.scalar(
                select(func.count(MaterialProgress.id)).where(
                    MaterialProgress.user_id == user.id,
                    MaterialProgress.is_mastered.is_(True),
                    MaterialProgress.skill == "vocabulary",
                )
            )
        )
        or 0
    )
    mastered_all = int(
        (
            await db.scalar(
                select(func.count(MaterialProgress.id)).where(
                    MaterialProgress.user_id == user.id,
                    MaterialProgress.is_mastered.is_(True),
                )
            )
        )
        or 0
    )
    mastered_grammar = int(
        (
            await db.scalar(
                select(func.count(MaterialProgress.id)).where(
                    MaterialProgress.user_id == user.id,
                    MaterialProgress.is_mastered.is_(True),
                    MaterialProgress.skill == "grammar",
                )
            )
        )
        or 0
    )

    # Combine legacy feed mastery with multi-context Curriculum + SRS mastery (never mastered after 1 single answer!)
    curr_wm_rows = (
        await db.scalars(
            select(UserWordMastery).where(
                UserWordMastery.user_id == user.id,
                UserWordMastery.correct_count >= 2,
                UserWordMastery.mastery_score >= 75,
            )
        )
    ).all()
    curr_mastered_words = sum(
        1 for wm in curr_wm_rows if len(set(wm.contexts_json or [])) >= 2
    )
    curr_mastered_grammar = int(
        (
            await db.scalar(
                select(func.count(UserGrammarMastery.id)).where(
                    UserGrammarMastery.user_id == user.id,
                    UserGrammarMastery.mastery_score >= 70,
                )
            )
        )
        or 0
    )
    curr_completed_lessons = int(
        (
            await db.scalar(
                select(func.count(LessonProgress.id)).where(
                    LessonProgress.user_id == user.id,
                    LessonProgress.direction == user.direction,
                    LessonProgress.status == "completed",
                )
            )
        )
        or 0
    )
    unresolved_mistakes = int(
        (
            await db.scalar(
                select(func.count(LearningMistake.id)).where(
                    LearningMistake.user_id == user.id,
                    LearningMistake.direction == user.direction,
                    LearningMistake.resolved.is_(False),
                )
            )
        )
        or 0
    )

    total_mastered_words = mastered_words + curr_mastered_words
    total_mastered_grammar = mastered_grammar + curr_mastered_grammar

    metrics = {
        "total_swipes": user.total_swipes,
        "total_unique_saves": user.total_unique_saves,
        "pet_feeds": pet.feed_count,
        "max_streak": user.max_streak,
        "mastered_words": total_mastered_words,
        "mastered_grammar": total_mastered_grammar,
    }

    items = []
    for ach in definitions:
        aid = ach["id"]
        cur = metrics.get(ach["metric"], 0)
        target = int(ach["target"])
        items.append(
            {
                **ach,
                "progress": min(cur, target),
                "raw_progress": cur,
                "unlocked": aid in unlocked_map,
                "unlocked_at": unlocked_map[aid].isoformat() if aid in unlocked_map and unlocked_map[aid] else None,
            }
        )

    # Count completed topics across user's active direction from structured curriculum path + legacy map
    from backend.app.services.adaptive import compute_topic_map_states
    from backend.app.services.curriculum_engine import build_learning_path

    map_nodes = await compute_topic_map_states(db, user, user.direction)
    legacy_completed_topics = sum(
        1 for n in map_nodes if n.get("tier", 1) > 0 and n.get("state") == "completed"
    )
    curr_path = await build_learning_path(db, user, user.direction)
    curr_summary = curr_path.get("adaptive_summary", {})
    completed_topics = max(legacy_completed_topics, int(curr_summary.get("completed_topics", 0)))

    stats = {
        "mastered_words": total_mastered_words,
        "mastered_materials": mastered_all + curr_mastered_words + curr_mastered_grammar,
        "mastered_grammar": total_mastered_grammar,
        "total_correct_answers": user.total_correct_answers,
        "completed_topics": completed_topics,
        "completed_lessons": curr_completed_lessons,
        "completed_sections": int(curr_summary.get("completed_sections", 0)),
        "due_reviews": int(curr_summary.get("due_words_count", 0)) + int(curr_summary.get("due_rules_count", 0)),
        "unresolved_mistakes": unresolved_mistakes,
        "total_swipes": user.total_swipes,
        "max_streak": user.max_streak,
        "current_streak": user.current_streak,
    }
    return items, stats


async def purchase_shop_item(db: AsyncSession, user: User, item_id: str) -> dict:
    store = get_content_store()
    item = store.shop_item(item_id)
    if not item:
        raise ValueError("Item not found")

    already = await db.scalar(
        select(PetInventory.id).where(
            PetInventory.user_id == user.id,
            PetInventory.item_id == item_id,
        )
    )
    if already is not None:
        raise ValueError("Item already owned")

    price = int(item["price"])
    # Atomic conditional balance deduction prevents concurrent negative-balance / double-spend race
    res = await db.execute(
        update(User)
        .where(User.id == user.id, User.oranges_balance >= price)
        .values(oranges_balance=User.oranges_balance - price)
    )
    if (res.rowcount or 0) != 1:
        raise ValueError("Not enough oranges")

    await db.refresh(user)
    db.add(PetInventory(user_id=user.id, item_id=item_id, item_type=item["type"]))
    db.add(
        RewardLedger(
            user_id=user.id,
            event_key=f"buy:{user.id}:{item_id}",
            oranges_delta=-price,
            reason=f"purchase:{item_id}",
        )
    )
    await db.flush()
    return {"item": item, "oranges_balance": user.oranges_balance}


async def update_pet_equipment(
    db: AsyncSession,
    user: User,
    item_id: str,
    equip: bool,
) -> PetState:
    store = get_content_store()
    eco_pet = store.economy.get("pet", {})
    max_acc = int(eco_pet.get("max_accessories", 3))
    max_toys = int(eco_pet.get("max_toys", 2))

    item = store.shop_item(item_id)
    if not item:
        raise ValueError("Item not found")

    owned = await db.scalar(
        select(PetInventory.id).where(
            PetInventory.user_id == user.id,
            PetInventory.item_id == item_id,
        )
    )
    if owned is None:
        raise ValueError("You do not own this item")

    pet = await get_or_create_pet(db, user)
    acc_map = {k: v for k, v in dict(pet.equipped_accessories_json or {}).items() if k != "eyes" and store.shop_item(v)}
    toys_list = [t for t in list(pet.equipped_toys_json or []) if store.shop_item(t)]

    if item["type"] == "rug":
        if equip:
            acc_map["rug"] = item_id
        else:
            if acc_map.get("rug") == item_id:
                del acc_map["rug"]
        pet.equipped_accessories_json = acc_map
    elif item["type"] == "accessory":
        slot = item["slot"]  # head | neck (guarantees zero overlap!)
        worn_count = sum(1 for k in acc_map if k != "rug")
        if equip:
            if slot not in acc_map and worn_count >= max_acc:
                raise ValueError(f"Maximum {max_acc} accessories can be equipped at once")
            acc_map[slot] = item_id
        else:
            if acc_map.get(slot) == item_id:
                del acc_map[slot]
        pet.equipped_accessories_json = acc_map
    else:
        if equip:
            if item_id not in toys_list:
                if len(toys_list) >= max_toys:
                    raise ValueError(f"Maximum {max_toys} toys can be placed at once")
                toys_list.append(item_id)
        else:
            toys_list = [t for t in toys_list if t != item_id]
        pet.equipped_toys_json = toys_list

    await db.flush()
    return pet

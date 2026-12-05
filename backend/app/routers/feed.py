from __future__ import annotations

import re
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import MaterialProgress, User, utcnow
from backend.app.security import get_current_user
from backend.app.services.adaptive import (
    TopicLockedError,
    build_adaptive_feed,
    update_material_mastery,
)
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import award_task_completion, check_and_unlock_achievements
from backend.app.services.limits import (
    get_limits_snapshot,
    get_or_create_daily_usage,
    is_premium_active,
)

router = APIRouter(prefix="/api/feed", tags=["feed"])


class SwipePayload(BaseModel):
    from_material_id: str | None = None
    to_material_id: str
    position_index: int = 0
    direction_delta: int = 1  # +1 down, -1 up (both count as completed transitions!)


class AnswerPayload(BaseModel):
    material_id: str = Field(max_length=64)
    selected_index: int | None = None
    text_answer: str | None = Field(default=None, max_length=120)
    tokens_answer: list[str] | None = Field(default=None, max_length=40)
    pairs_completed: bool | None = None
    matched_pairs: list[list[str]] | None = Field(default=None, max_length=12)
    hints_used: int = 0
    first_try: bool = True


class HintPayload(BaseModel):
    material_id: str
    stage: int  # 1, 2, or 3


def _normalize_text(s: str) -> str:
    return re.sub(r"[^\w\s']", "", s.strip().lower()).strip()


async def _get_or_create_progress(
    db: AsyncSession,
    user: User,
    direction: str,
    material: dict,
) -> MaterialProgress:
    prog = await db.scalar(
        select(MaterialProgress).where(
            MaterialProgress.user_id == user.id,
            MaterialProgress.direction == direction,
            MaterialProgress.material_id == material["id"],
        )
    )
    if prog is None:
        prog = MaterialProgress(
            user_id=user.id,
            direction=direction,
            material_id=material["id"],
            topic_id=material["topic_id"],
            material_format=material.get("format", "word_intro"),
            skill=material.get("skill", "vocabulary"),
            seen_count=0,
        )
        db.add(prog)
        await db.flush()
    return prog


@router.get("")
async def get_feed(
    topic_id: str | None = Query(default=None),
    limit: int = Query(default=95, ge=5, le=120),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    limits = await get_limits_snapshot(db, user)
    direction = user.direction
    try:
        cards = await build_adaptive_feed(
            db=db,
            user=user,
            direction=direction,
            mood_today=limits["mood_today"],
            topic_id=topic_id,
            limit=limit,
        )
    except TopicLockedError as exc:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "topic_locked",
                "topic_id": exc.topic_id,
                "title_ru": exc.title_ru,
                "title_en": exc.title_en,
                "missing_prerequisites": exc.missing_prerequisites,
                "message_ru": exc.message_ru,
                "message_en": exc.message_en,
            },
        ) from exc
    # Because build_adaptive_feed always places the next unstudied/unmastered step at index 0,
    # only resume to last_card_id if it is still near the head of the active topic.
    saved_pos = 0
    if not topic_id and cards:
        last_card_id = (
            user.feed_last_card_ru_en if direction == "ru_en" else user.feed_last_card_en_ru
        )
        if last_card_id:
            for idx, c in enumerate(cards[:8]):
                if c.get("id") == last_card_id and not c.get("is_mastered"):
                    saved_pos = idx
                    break

    await db.commit()
    return {
        "direction": direction,
        "topic_id": topic_id,
        "resume_index": saved_pos,
        "easing_active": limits["mood_today"] in {"tired", "angry", "bad"},
        "limits": limits,
        "cards": cards,
    }


@router.post("/swipe")
async def record_swipe(
    body: SwipePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Record a completed transition between educational cards (either up or down).
    Enforces 20 swipes/day for free accounts (resets at 00:00 in user's timezone).
    Never awards oranges for swiping alone!
    """
    store = get_content_store()
    free_limit = int(store.economy.get("subscription", {}).get("free_daily_swipe_limit", 20))
    premium, _ = await is_premium_active(db, user)
    usage = await get_or_create_daily_usage(db, user)

    if not premium and usage.swipes_count >= free_limit:
        limits = await get_limits_snapshot(db, user)
        await db.commit()
        return {
            "allowed": False,
            "limit_reached": True,
            "limits": limits,
            "new_achievements": [],
        }

    usage.swipes_count += 1
    user.total_swipes += 1
    user.last_active_at = utcnow()

    direction = user.direction
    if direction == "ru_en":
        user.feed_position_ru_en = max(0, body.position_index)
        user.feed_last_card_ru_en = body.to_material_id
    else:
        user.feed_position_en_ru = max(0, body.position_index)
        user.feed_last_card_en_ru = body.to_material_id

    # Mark departed card as seen if the user studied it and swiped onward (e.g., card #0 word_intro)
    if body.from_material_id:
        from_mat = store.material(direction, body.from_material_id)
        if from_mat:
            from_prog = await _get_or_create_progress(db, user, direction, from_mat)
            if from_prog.seen_count == 0:
                from_prog.seen_count = 1
                from_prog.last_seen_at = utcnow()

    # Mark destination card as seen (viewing does NOT mark mastered!)
    mat = store.material(direction, body.to_material_id)
    if mat:
        prog = await _get_or_create_progress(db, user, direction, mat)
        prog.seen_count += 1
        prog.last_seen_at = utcnow()

    new_achievements = await check_and_unlock_achievements(db, user)
    limits = await get_limits_snapshot(db, user)
    await db.commit()

    return {
        "allowed": True,
        "limit_reached": limits["swipe_limit_reached"],
        "limits": limits,
        "new_achievements": new_achievements,
    }


@router.post("/hint")
async def request_hint(
    body: HintPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    mat = get_content_store().material(direction, body.material_id)
    if not mat:
        raise HTTPException(status_code=404, detail="Material not found")

    hints = mat.get("hints") or []
    stage = max(1, min(3, body.stage))
    hint_text = hints[stage - 1] if stage - 1 < len(hints) else (hints[-1] if hints else "")

    prog = await _get_or_create_progress(db, user, direction, mat)
    prog.hints_used_total += 1
    await db.commit()

    return {
        "stage": stage,
        "max_stage": min(3, len(hints)) or 3,
        "text": hint_text,
    }


@router.post("/answer")
async def submit_answer(
    body: AnswerPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    mat = get_content_store().material(direction, body.material_id)
    if not mat:
        raise HTTPException(status_code=404, detail="Material not found")

    fmt = mat.get("format")
    is_correct = False
    correct_display = ""

    if fmt in ("standard_quiz", "chat_dialogue", "image_guess_mcq"):
        correct_idx = int(mat.get("correct_index", 0))
        opts = mat.get("options") or []
        correct_display = opts[correct_idx] if correct_idx < len(opts) else ""
        is_correct = body.selected_index == correct_idx
    elif fmt == "image_guess_input":
        accepted = [_normalize_text(a) for a in (mat.get("accepted_answers") or [])]
        correct_display = (mat.get("accepted_answers") or [""])[0]
        user_norm = _normalize_text(body.text_answer or "")
        is_correct = bool(user_norm) and user_norm in accepted
    elif fmt == "sentence_builder":
        expected = [t.strip().lower() for t in (mat.get("correct_tokens") or [])]
        correct_display = " ".join(mat.get("correct_tokens") or [])
        got = [t.strip().lower() for t in (body.tokens_answer or [])]
        is_correct = got == expected
    elif fmt == "two_columns":
        expected_pairs = {(p["left"].strip().lower(), p["right"].strip().lower()) for p in (mat.get("pairs") or [])}
        if body.matched_pairs is not None:
            submitted = {
                (pair[0].strip().lower(), pair[1].strip().lower())
                for pair in body.matched_pairs
                if isinstance(pair, list) and len(pair) == 2
            }
            is_correct = bool(expected_pairs) and submitted == expected_pairs
        else:
            is_correct = False
        correct_display = "OK"
    else:
        raise HTTPException(status_code=400, detail="This card format does not take graded answers")

    prog = await _get_or_create_progress(db, user, direction, mat)
    prog.seen_count = max(1, prog.seen_count)

    # Server-authoritative integrity: on first attempt, never trust client-forged 0 hints if
    # /api/feed/hint was already invoked; on subsequent independent retry attempts, evaluate THIS attempt's hints!
    server_first_try = prog.attempts_count == 0
    clamped_hints = max(0, min(3, body.hints_used))
    server_hints_used = max(prog.hints_used_total, clamped_hints) if server_first_try else clamped_hints
    update_material_mastery(prog, is_correct=is_correct, hints_used=server_hints_used)

    usage = await get_or_create_daily_usage(db, user)
    premium, _ = await is_premium_active(db, user)

    reward_info = {
        "oranges_awarded": 0,
        "streak_bonus": 0,
        "xp_awarded": 0,
        "fed": False,
        "stage_up": False,
        "oranges_balance": user.oranges_balance,
    }

    if is_correct:
        user.total_correct_answers += 1
        user.current_streak += 1
        if user.current_streak > user.max_streak:
            user.max_streak = user.current_streak
        reward_info = await award_task_completion(
            db=db,
            user=user,
            usage=usage,
            progress=prog,
            hints_used=server_hints_used,
            first_try=server_first_try,
            is_premium=premium,
        )
    else:
        user.current_streak = 0

    new_achievements = await check_and_unlock_achievements(db, user)
    await db.commit()

    celebration_tier = "none"
    if is_correct:
        if user.current_streak >= 5 and user.current_streak % 5 == 0:
            celebration_tier = "streak"
        elif server_first_try and server_hints_used == 0:
            celebration_tier = "perfect"
        else:
            celebration_tier = "good"

    return {
        "is_correct": is_correct,
        "correct_display": correct_display,
        "explanation_wrong": mat.get("explanation_wrong", "") if not is_correct else "",
        "mastery_score": prog.mastery_score,
        "is_mastered": prog.is_mastered,
        "current_streak": user.current_streak,
        "max_streak": user.max_streak,
        "celebration_tier": celebration_tier,
        "reward": reward_info,
        "new_achievements": new_achievements,
    }

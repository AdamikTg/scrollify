from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import DiagnosticResult, RewardLedger, User
from backend.app.security import get_current_user
from backend.app.services.adaptive import (
    evaluate_diagnostic,
    get_user_declared_level,
    select_next_diagnostic_question,
    set_user_declared_level,
)
from backend.app.services.content_loader import get_content_store

router = APIRouter(prefix="/api/diagnostic", tags=["diagnostic"])


class DiagnosticAnswerItem(BaseModel):
    question_id: str
    selected_index: int


class DiagnosticNextPayload(BaseModel):
    answered: list[DiagnosticAnswerItem] = []


class DiagnosticCompletePayload(BaseModel):
    answered: list[DiagnosticAnswerItem]


@router.post("/next")
async def next_diagnostic_question(
    body: DiagnosticNextPayload,
    user: User = Depends(get_current_user),
) -> dict:
    direction = user.direction
    store = get_content_store()
    bank_by_id = {q["id"]: q for q in store.diagnostic_bank(direction)}

    evaluated_answers = []
    for item in body.answered:
        q = bank_by_id.get(item.question_id)
        if not q:
            continue
        evaluated_answers.append(
            {
                "question_id": q["id"],
                "difficulty": q.get("difficulty", 1),
                "skill": q.get("skill", "vocabulary"),
                "topic_id": q.get("topic_id"),
                "is_correct": item.selected_index == q.get("correct_index"),
            }
        )

    starting_level = get_user_declared_level(user, direction)
    next_q = select_next_diagnostic_question(direction, evaluated_answers, starting_level)

    if next_q is None:
        return {"done": True, "index": len(evaluated_answers), "total": 10, "question": None}

    # Hide correct_index on wire, or send clean sanitized question
    sanitized = {
        "id": next_q["id"],
        "difficulty": next_q["difficulty"],
        "skill": next_q["skill"],
        "topic_id": next_q.get("topic_id"),
        "question": next_q.get("question_ru") if direction == "ru_en" else next_q.get("question_en"),
        "prompt": next_q.get("prompt_en") if direction == "ru_en" else next_q.get("prompt_ru"),
        "tts_text": next_q.get("tts_text"),
        "is_listening": bool(next_q.get("is_listening", False)),
        "options": next_q["options"],
    }
    return {
        "done": False,
        "index": len(evaluated_answers) + 1,
        "total": 10,
        "question": sanitized,
    }


@router.post("/complete")
async def complete_diagnostic(
    body: DiagnosticCompletePayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    direction = user.direction
    store = get_content_store()
    bank_by_id = {q["id"]: q for q in store.diagnostic_bank(direction)}

    if not body.answered:
        raise HTTPException(status_code=400, detail="No diagnostic answers submitted")

    evaluated = []
    for item in body.answered:
        q = bank_by_id.get(item.question_id)
        if not q:
            continue
        evaluated.append(
            {
                "question_id": q["id"],
                "difficulty": q.get("difficulty", 1),
                "skill": q.get("skill", "vocabulary"),
                "topic_id": q.get("topic_id"),
                "selected_index": item.selected_index,
                "correct_index": q.get("correct_index"),
                "is_correct": item.selected_index == q.get("correct_index"),
            }
        )

    declared = get_user_declared_level(user, direction)
    summary = evaluate_diagnostic(direction, evaluated, declared_level=declared)

    record = DiagnosticResult(
        user_id=user.id,
        direction=direction,
        estimated_level=summary["estimated_level"],
        cefr_label=summary["cefr_label"],
        skills_json=summary["skills"],
        strengths_json=summary["strengths"],
        recommended_topics_json=summary["recommended_topics"],
        route_json=summary["route"],
        answers_json=evaluated,
    )
    db.add(record)

    if direction == "ru_en":
        user.diagnostic_completed_ru_en = True
    else:
        user.diagnostic_completed_en_ru = True
    set_user_declared_level(user, direction, summary["estimated_level"])

    # One-time diagnostic bonus oranges per direction
    event_key = f"diag_bonus:{user.id}:{direction}"
    already_bonus = await db.scalar(select(RewardLedger.id).where(RewardLedger.event_key == event_key))
    bonus_oranges = 0
    if already_bonus is None:
        bonus_oranges = int(store.economy.get("oranges", {}).get("diagnostic_completion_bonus", 15))
        user.oranges_balance += bonus_oranges
        db.add(
            RewardLedger(
                user_id=user.id,
                event_key=event_key,
                oranges_delta=bonus_oranges,
                reason="diagnostic_complete",
            )
        )

    await db.commit()
    return {
        **summary,
        "oranges_bonus": bonus_oranges,
        "oranges_balance": user.oranges_balance,
    }


@router.post("/skip")
async def skip_diagnostic(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if user.direction == "ru_en":
        user.diagnostic_completed_ru_en = True
    else:
        user.diagnostic_completed_en_ru = True
    await db.commit()
    return {"ok": True, "skipped": True}


@router.get("/latest")
async def get_latest_diagnostic(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    latest = await db.scalar(
        select(DiagnosticResult)
        .where(
            DiagnosticResult.user_id == user.id,
            DiagnosticResult.direction == user.direction,
        )
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )
    if not latest:
        return {"has_result": False}
    return {
        "has_result": True,
        "estimated_level": latest.estimated_level,
        "cefr_label": latest.cefr_label,
        "skills": latest.skills_json,
        "strengths": latest.strengths_json,
        "recommended_topics": latest.recommended_topics_json,
        "route": latest.route_json,
        "created_at": latest.created_at.isoformat(),
    }

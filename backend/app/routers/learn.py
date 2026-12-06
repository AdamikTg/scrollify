from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import User
from backend.app.security import get_current_user
from backend.app.services.curriculum_engine import (
    build_learning_path,
    complete_lesson,
    start_lesson,
    submit_lesson_step,
)

router = APIRouter(prefix="/api/learn", tags=["learn"])


class StartLessonPayload(BaseModel):
    restart: bool = False


class SubmitStepPayload(BaseModel):
    step_index: int
    answer: Any = None


@router.get("/path")
async def get_learning_path(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await build_learning_path(db, user, user.direction)


@router.get("/topics/{topic_id}")
async def get_topic_detail(
    topic_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    path = await build_learning_path(db, user, user.direction)
    for sec in path["sections"]:
        for t in sec["topics"]:
            if t["id"] == topic_id:
                if t["state"] == "locked":
                    raise HTTPException(
                        status_code=403,
                        detail=t.get("lock_reason") or "Тема пока заблокирована.",
                    )
                return {"section": {"id": sec["id"], "title": sec["title"], "accent": sec["accent"], "cefr": sec["cefr"]}, "topic": t}
    raise HTTPException(status_code=404, detail="Topic not found")


@router.post("/lessons/{topic_id}/{lesson_id}/start")
async def api_start_lesson(
    topic_id: str,
    lesson_id: str,
    body: StartLessonPayload | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    restart = bool(body.restart) if body else False
    return await start_lesson(db, user, user.direction, topic_id, lesson_id, restart=restart)


@router.post("/lessons/{topic_id}/{lesson_id}/step")
async def api_submit_lesson_step(
    topic_id: str,
    lesson_id: str,
    body: SubmitStepPayload,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await submit_lesson_step(
        db,
        user,
        user.direction,
        topic_id,
        lesson_id,
        step_index=body.step_index,
        answer=body.answer,
    )


@router.post("/lessons/{topic_id}/{lesson_id}/complete")
async def api_complete_lesson(
    topic_id: str,
    lesson_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await complete_lesson(db, user, user.direction, topic_id, lesson_id)

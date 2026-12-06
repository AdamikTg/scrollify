"""Scrollify Structured Learning Engine:
- Sequential Sections -> Topics -> Multi-Lesson Path with strict server-side prerequisite locks
- Full 5-stage pedagogy: Vocabulary Intro -> Grammar Explanation -> Diverse Practice -> Checkpoint -> Results
- SM-2-inspired Spaced Repetition (UserWordMastery, UserGrammarMastery) + LearningMistake tracking
- Mid-lesson progress persistence & exact step resume
- Anti-cheat answer verification (expected answers never leaked to client on exercises/checkpoints)
"""
from __future__ import annotations

import hashlib
import random
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import (
    LearningMistake,
    LessonProgress,
    RewardLedger,
    User,
    UserGrammarMastery,
    UserWordMastery,
    utcnow,
)
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import (
    check_and_unlock_achievements,
    compute_pet_stage,
    get_or_create_pet,
)
from backend.app.services.limits import get_or_create_daily_usage


def _normalize_text(val: str) -> str:
    s = (val or "").strip().lower()
    s = re.sub(r"[.!?,;:«»\"'’`]+", "", s)
    s = re.sub(r"\s+", " ", s)
    return s


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _deterministic_shuffle(items: list[Any], seed_str: str) -> list[Any]:
    out = list(items)
    seed = int(hashlib.sha256(seed_str.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)
    rng.shuffle(out)
    # Avoid returning exact original order when length >= 2
    if len(out) >= 2 and out == items:
        out.append(out.pop(0))
    return out


def _flatten_topics(curriculum: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    ordered: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for sec in curriculum.get("sections", []):
        for topic in sec.get("topics", []):
            ordered.append((sec, topic))
    return ordered


def _find_topic_and_lesson(
    curriculum: dict[str, Any], topic_id: str, lesson_id: str | None = None
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    for sec, topic in _flatten_topics(curriculum):
        if topic["id"] == topic_id:
            if lesson_id is None:
                return sec, topic, None
            for les in topic.get("lessons", []):
                if les["id"] == lesson_id:
                    return sec, topic, les
            raise HTTPException(status_code=404, detail="Lesson not found")
    raise HTTPException(status_code=404, detail="Topic not found")


def _all_words_index(curriculum: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    idx: dict[str, tuple[str, dict[str, Any]]] = {}
    for _, topic in _flatten_topics(curriculum):
        for w in topic.get("words", []):
            idx[w["key"]] = (topic["id"], w)
    return idx


def _all_rules_index(curriculum: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    idx: dict[str, tuple[str, dict[str, Any]]] = {}
    for _, topic in _flatten_topics(curriculum):
        for r in topic.get("grammar_rules", []):
            idx[r["id"]] = (topic["id"], r)
    return idx


def _sanitize_step_for_client(step: dict[str, Any]) -> dict[str, Any]:
    """Strip expected answers and post-answer explanations before sending interactive steps to the client."""
    st_type = step.get("type", "")
    if st_type in ("vocab_intro", "grammar_intro"):
        return dict(step)

    out = {
        k: v
        for k, v in step.items()
        if k not in ("expected", "explanation_correct", "explanation_wrong", "tokens", "pairs")
    }
    if st_type == "sentence_builder":
        tokens = step.get("tokens", [])
        out["word_bank"] = _deterministic_shuffle(tokens, f"wb:{step['id']}")
    elif st_type == "match_pairs":
        pairs = step.get("pairs", [])
        out["left_items"] = [{"id": p["key"], "text": p["left"]} for p in pairs]
        right_raw = [{"id": p["key"], "text": p["right"]} for p in pairs]
        out["right_items"] = _deterministic_shuffle(right_raw, f"mp:{step['id']}")
    return out


async def _load_user_learning_maps(
    db: AsyncSession, user: User, direction: str
) -> tuple[
    dict[tuple[str, str], LessonProgress],
    dict[str, UserWordMastery],
    dict[str, UserGrammarMastery],
    list[LearningMistake],
]:
    lp_rows = (
        await db.scalars(
            select(LessonProgress).where(
                LessonProgress.user_id == user.id,
                LessonProgress.direction == direction,
            )
        )
    ).all()
    lp_map = {(r.topic_id, r.lesson_id): r for r in lp_rows}

    wm_rows = (
        await db.scalars(
            select(UserWordMastery).where(
                UserWordMastery.user_id == user.id,
                UserWordMastery.direction == direction,
            )
        )
    ).all()
    wm_map = {r.word_key: r for r in wm_rows}

    gm_rows = (
        await db.scalars(
            select(UserGrammarMastery).where(
                UserGrammarMastery.user_id == user.id,
                UserGrammarMastery.direction == direction,
            )
        )
    ).all()
    gm_map = {r.rule_id: r for r in gm_rows}

    mistakes = list(
        (
            await db.scalars(
                select(LearningMistake)
                .where(
                    LearningMistake.user_id == user.id,
                    LearningMistake.direction == direction,
                    LearningMistake.resolved.is_(False),
                )
                .order_by(LearningMistake.created_at.desc())
                .limit(40)
            )
        ).all()
    )
    return lp_map, wm_map, gm_map, mistakes


def _topic_is_completed(topic: dict[str, Any], lp_map: dict[tuple[str, str], LessonProgress]) -> bool:
    """A topic is considered completed once its Knowledge Checkpoint lesson is passed."""
    lessons = topic.get("lessons", [])
    cp = next((l for l in lessons if l.get("kind") == "checkpoint"), lessons[-1] if lessons else None)
    if not cp:
        return False
    row = lp_map.get((topic["id"], cp["id"]))
    return bool(row and row.status == "completed")


async def build_learning_path(db: AsyncSession, user: User, direction: str) -> dict[str, Any]:
    store = get_content_store()
    curriculum = store.curriculum(direction)
    is_ru = user.ui_language == "ru"
    now = utcnow()

    lp_map, wm_map, gm_map, unresolved_mistakes = await _load_user_learning_maps(db, user, direction)
    flat_topics = _flatten_topics(curriculum)

    # Determine strict sequential unlock state for every topic & every lesson inside it
    prev_topic_done = True
    prev_topic_title = ""
    current_assigned = False

    topic_states_by_id: dict[str, dict[str, Any]] = {}
    current_focus: dict[str, Any] | None = None
    completed_topics_count = 0
    completed_lessons_count = 0
    total_lessons_count = 0

    for sec, topic in flat_topics:
        tid = topic["id"]
        lessons = topic.get("lessons", [])
        total_lessons_count += len(lessons)
        topic_unlocked = prev_topic_done
        topic_done = _topic_is_completed(topic, lp_map)

        lesson_views: list[dict[str, Any]] = []
        prev_lesson_done = topic_unlocked
        prev_lesson_title = ""
        completed_in_topic = 0

        for idx, les in enumerate(lessons):
            lid = les["id"]
            row = lp_map.get((tid, lid))
            is_done = bool(row and row.status == "completed")
            if is_done:
                completed_in_topic += 1
                completed_lessons_count += 1

            if not topic_unlocked:
                l_state = "locked"
                l_lock_reason = (
                    f"Сначала пройди проверку в теме «{prev_topic_title}»"
                    if is_ru
                    else f"Complete the checkpoint in «{prev_topic_title}» first"
                )
            elif is_done:
                l_state = "completed"
                l_lock_reason = None
            elif prev_lesson_done:
                l_state = "current" if (not current_assigned) else "available"
                l_lock_reason = None
            else:
                l_state = "locked"
                l_lock_reason = (
                    f"Сначала заверши «{prev_lesson_title}»"
                    if is_ru
                    else f"Finish «{prev_lesson_title}» first"
                )

            can_resume = bool(
                row
                and row.status == "in_progress"
                and row.current_step_index > 0
                and len(row.active_steps_json or []) > 0
            )
            step_total = len(row.active_steps_json) if (row and row.active_steps_json) else max(len(les.get("steps", [])), 4)

            lv = {
                "id": lid,
                "order": les["order"],
                "kind": les["kind"],
                "title": les["title"],
                "subtitle": les["subtitle"],
                "estimated_min": les.get("estimated_min", 3),
                "oranges_reward": les.get("oranges_reward", 10),
                "pass_threshold": les.get("pass_threshold", 0),
                "state": l_state,
                "lock_reason": l_lock_reason,
                "best_accuracy": row.best_accuracy if row else 0,
                "attempts": row.attempts if row else 0,
                "can_resume": can_resume,
                "resume_step": row.current_step_index if can_resume else 0,
                "total_steps": step_total,
            }
            lesson_views.append(lv)

            if l_state == "current" and not current_assigned:
                current_assigned = True
                current_focus = {
                    "section_id": sec["id"],
                    "section_title": sec["title"],
                    "topic_id": tid,
                    "topic_title": topic["title"],
                    "lesson_id": lid,
                    "lesson_title": les["title"],
                    "lesson_kind": les["kind"],
                    "can_resume": can_resume,
                    "resume_step": lv["resume_step"],
                    "total_steps": step_total,
                }

            # Lesson 6 (adaptive_review) is optional bonus after checkpoint, never blocks next topic
            if les["kind"] == "checkpoint":
                prev_lesson_done = is_done
            else:
                prev_lesson_done = is_done
            prev_lesson_title = les["title"]

        if topic_done:
            t_state = "completed"
            completed_topics_count += 1
            t_lock_reason = None
        elif not topic_unlocked:
            t_state = "locked"
            t_lock_reason = (
                f"Чтобы открыть эту тему, сдай проверку в теме «{prev_topic_title}» (от 70%)."
                if is_ru
                else f"Pass the checkpoint in «{prev_topic_title}» (70%+) to unlock this topic."
            )
        else:
            has_current_lesson = any(lv["state"] == "current" for lv in lesson_views)
            t_state = "current" if has_current_lesson else "available"
            t_lock_reason = None

        core_lessons = [l for l in lessons if l["kind"] != "adaptive_review"]
        core_done = sum(
            1 for l in core_lessons if (lp_map.get((tid, l["id"])) and lp_map[(tid, l["id"])].status == "completed")
        )
        progress_pct = round((core_done / max(1, len(core_lessons))) * 100)

        # Count weak/due words in this topic for SRS badge
        due_in_topic = 0
        for w in topic.get("words", []):
            wm = wm_map.get(w["key"])
            if wm and (wm.mastery_score < 60 or (_ensure_utc(wm.next_review_at) and _ensure_utc(wm.next_review_at) <= now)):
                due_in_topic += 1

        next_lesson = next((lv for lv in lesson_views if lv["state"] in ("current", "available")), lesson_views[0] if lesson_views else None)

        topic_states_by_id[tid] = {
            "id": tid,
            "section_id": sec["id"],
            "order": topic["order"],
            "icon_key": topic["icon_key"],
            "image": topic.get("image"),
            "title": topic["title"],
            "title_target": topic.get("title_target", topic["title"]),
            "description": topic["description"],
            "state": t_state,
            "lock_reason": t_lock_reason,
            "progress_pct": progress_pct,
            "completed_lessons": completed_in_topic,
            "total_lessons": len(lessons),
            "words_count": len(topic.get("words", [])),
            "grammar_count": len(topic.get("grammar_rules", [])),
            "due_reviews": due_in_topic,
            "next_lesson": next_lesson,
            "lessons": lesson_views,
        }

        prev_topic_done = topic_done
        prev_topic_title = topic["title"]

    # Group back into sections with section progress
    sections_out: list[dict[str, Any]] = []
    completed_sections_count = 0
    for sec in curriculum.get("sections", []):
        sec_topics = [topic_states_by_id[t["id"]] for t in sec.get("topics", [])]
        done_t = sum(1 for t in sec_topics if t["state"] == "completed")
        if sec_topics and done_t == len(sec_topics):
            completed_sections_count += 1
        sec_state = (
            "completed"
            if (sec_topics and done_t == len(sec_topics))
            else ("active" if any(t["state"] in ("current", "available") for t in sec_topics) else "locked")
        )
        sections_out.append(
            {
                "id": sec["id"],
                "order": sec["order"],
                "cefr": sec["cefr"],
                "title": sec["title"],
                "subtitle": sec["subtitle"],
                "accent": sec["accent"],
                "state": sec_state,
                "completed_topics": done_t,
                "total_topics": len(sec_topics),
                "progress_pct": round((done_t / max(1, len(sec_topics))) * 100),
                "topics": sec_topics,
            }
        )

    # Adaptive / SRS summary
    due_words = [
        {
            "key": wm.word_key,
            "word": wm.word_text,
            "translation": wm.translation,
            "topic_id": wm.topic_id,
            "mastery_score": wm.mastery_score,
            "wrong_count": wm.wrong_count,
        }
        for wm in wm_map.values()
        if wm.mastery_score < 65 or (_ensure_utc(wm.next_review_at) and _ensure_utc(wm.next_review_at) <= now)
    ]
    due_words.sort(key=lambda x: (x["mastery_score"], -x["wrong_count"]))

    due_rules = [
        {
            "id": gm.rule_id,
            "title": gm.rule_title,
            "topic_id": gm.topic_id,
            "mastery_score": gm.mastery_score,
            "wrong_count": gm.wrong_count,
        }
        for gm in gm_map.values()
        if gm.mastery_score < 65 or (_ensure_utc(gm.next_review_at) and _ensure_utc(gm.next_review_at) <= now)
    ]

    mastered_words_count = sum(1 for wm in wm_map.values() if wm.mastery_score >= 70)
    mastered_rules_count = sum(1 for gm in gm_map.values() if gm.mastery_score >= 70)

    return {
        "direction": direction,
        "course_title": curriculum.get("title", "Scrollify"),
        "sections": sections_out,
        "current_focus": current_focus,
        "adaptive_summary": {
            "due_words_count": len(due_words),
            "due_rules_count": len(due_rules),
            "unresolved_mistakes_count": len(unresolved_mistakes),
            "weak_words": due_words[:6],
            "weak_rules": due_rules[:4],
            "mastered_words": mastered_words_count,
            "mastered_rules": mastered_rules_count,
            "completed_lessons": completed_lessons_count,
            "total_lessons": total_lessons_count,
            "completed_topics": completed_topics_count,
            "total_topics": len(flat_topics),
            "completed_sections": completed_sections_count,
            "total_sections": len(sections_out),
        },
    }


def _build_adaptive_word_step(
    word: dict[str, Any],
    all_words: list[dict[str, Any]],
    step_id: str,
    mode: str,
    is_ru: bool,
) -> dict[str, Any]:
    en_pool = [w["word"] for w in all_words if w["word"] != word["word"]]
    ru_pool = [w["translation"] for w in all_words if w["translation"] != word["translation"]]
    if mode == "en_ru":
        opts = _deterministic_shuffle([word["translation"]] + ru_pool[:3], step_id)
        return {
            "id": step_id,
            "type": "translate_en_ru",
            "is_adaptive_review": True,
            "adaptive_badge": "Повторение сложного слова" if is_ru else "Smart Review",
            "prompt": (
                f"Повторим слово «{word['word']}» — как оно переводится?"
                if is_ru
                else f"Review: what does «{word['word']}» mean?"
            ),
            "tts_text": word["word"],
            "tts_lang": "en" if is_ru else "ru",
            "options": opts,
            "expected": word["translation"],
            "word_keys": [word["key"]],
            "explanation_correct": f"Отлично! Ты уверенно вспомнил «{word['word']}» = «{word['translation']}».",
            "explanation_wrong": f"Запомни: «{word['word']}» переводится как «{word['translation']}». Пример: {word['example']}",
        }
    opts = _deterministic_shuffle([word["word"]] + en_pool[:3], step_id)
    return {
        "id": step_id,
        "type": "translate_ru_en",
        "is_adaptive_review": True,
        "adaptive_badge": "Повторение сложного слова" if is_ru else "Smart Review",
        "prompt": (
            f"Как перевести «{word['translation']}»?"
            if is_ru
            else f"Translate «{word['translation']}»"
        ),
        "source_text": word["translation"],
        "tts_text": word["word"],
        "tts_lang": "en" if is_ru else "ru",
        "options": opts,
        "expected": word["word"],
        "word_keys": [word["key"]],
        "explanation_correct": f"Верно! «{word['translation']}» — это «{word['word']}» ({word['ipa']}).",
        "explanation_wrong": f"Правильно: «{word['word']}» ({word['ipa']}). Пример: {word['example']}",
    }


def _assemble_adaptive_steps(
    curriculum: dict[str, Any],
    topic: dict[str, Any],
    lesson: dict[str, Any],
    wm_map: dict[str, UserWordMastery],
    mistakes: list[LearningMistake],
    is_ru: bool,
) -> list[dict[str, Any]]:
    now = utcnow()
    words_idx = _all_words_index(curriculum)
    all_words = [w for _, w in words_idx.values()]

    # Find weak / mistaken / SRS-due words across this topic & prior topics
    weak_keys: list[str] = []
    for m in mistakes:
        if m.item_type == "word" and m.item_key in words_idx and m.item_key not in weak_keys:
            weak_keys.append(m.item_key)
    scored_wm = sorted(
        wm_map.values(),
        key=lambda r: (
            0 if (_ensure_utc(r.next_review_at) and _ensure_utc(r.next_review_at) <= now) else 1,
            r.mastery_score,
            -r.wrong_count,
        ),
    )
    for wm in scored_wm:
        if wm.word_key in words_idx and wm.word_key not in weak_keys and (
            wm.mastery_score < 70 or (_ensure_utc(wm.next_review_at) and _ensure_utc(wm.next_review_at) <= now)
        ):
            weak_keys.append(wm.word_key)

    if lesson["kind"] == "adaptive_review":
        # Build personalized 4-5 exercise review strictly from real weak/due words + topic error task
        steps: list[dict[str, Any]] = []
        chosen_keys = list(weak_keys[:4])
        for w in topic.get("words", []):
            if len(chosen_keys) >= 4:
                break
            if w["key"] not in chosen_keys:
                chosen_keys.append(w["key"])
        for i, wk in enumerate(chosen_keys):
            _, wobj = words_idx[wk]
            mode = "en_ru" if i % 2 == 0 else "ru_en"
            steps.append(_build_adaptive_word_step(wobj, all_words, f"{lesson['id']}_sr_{i}_{wk}", mode, is_ru))
        # Add pair matching for those reviewed words so formats stay varied
        if len(chosen_keys) >= 3:
            pairs = [
                {"left": words_idx[wk][1]["word"], "right": words_idx[wk][1]["translation"], "key": wk}
                for wk in chosen_keys[:4]
            ]
            steps.append(
                {
                    "id": f"{lesson['id']}_sr_pairs",
                    "type": "match_pairs",
                    "is_adaptive_review": True,
                    "adaptive_badge": "Закрепление повторения" if is_ru else "Consolidation",
                    "prompt": "Соедини слова из твоего повторения" if is_ru else "Match your review words",
                    "pairs": pairs,
                    "word_keys": chosen_keys[:4],
                    "explanation_correct": "Отлично! Сложные слова закреплены." if is_ru else "Great! Weak words reinforced.",
                    "explanation_wrong": "Ничего страшного — оставшиеся сложные слова появятся снова через короткий интервал.",
                }
            )
        return steps

    # Standard lesson: copy authored steps, adaptively inject up to 2 targeted review items for mistaken/weak words
    base_steps = [dict(s) for s in lesson.get("steps", [])]
    if lesson["kind"] in ("practice", "dialogue"):
        # Prioritize unresolved mistakes and any word with prior errors & mastery < 75
        reinforce_keys = list(weak_keys)
        for wm in sorted(wm_map.values(), key=lambda r: (r.mastery_score, -r.wrong_count)):
            if wm.wrong_count > 0 and wm.mastery_score < 75 and wm.word_key in words_idx and wm.word_key not in reinforce_keys:
                reinforce_keys.append(wm.word_key)

        injected = 0
        for wk in reinforce_keys:
            if injected >= 2:
                break
            _, wobj = words_idx[wk]
            mode = "ru_en" if injected == 0 else "en_ru"
            base_steps.append(
                _build_adaptive_word_step(wobj, all_words, f"{lesson['id']}_adapt_{injected}_{wk}", mode, is_ru)
            )
            injected += 1

    return base_steps


async def start_lesson(
    db: AsyncSession,
    user: User,
    direction: str,
    topic_id: str,
    lesson_id: str,
    restart: bool = False,
) -> dict[str, Any]:
    store = get_content_store()
    curriculum = store.curriculum(direction)
    sec, topic, lesson = _find_topic_and_lesson(curriculum, topic_id, lesson_id)
    assert lesson is not None

    # Enforce strict server-side prerequisite locks!
    path = await build_learning_path(db, user, direction)
    topic_view = next((t for s in path["sections"] for t in s["topics"] if t["id"] == topic_id), None)
    if not topic_view or topic_view["state"] == "locked":
        raise HTTPException(
            status_code=403,
            detail=(topic_view or {}).get("lock_reason") or "Эта тема пока заблокирована.",
        )
    lesson_view = next((l for l in topic_view["lessons"] if l["id"] == lesson_id), None)
    if not lesson_view or lesson_view["state"] == "locked":
        raise HTTPException(
            status_code=403,
            detail=(lesson_view or {}).get("lock_reason") or "Сначала пройди предыдущий урок.",
        )

    lp_map, wm_map, _, mistakes = await _load_user_learning_maps(db, user, direction)
    row = lp_map.get((topic_id, lesson_id))
    is_ru = user.ui_language == "ru"

    if row is None:
        steps = _assemble_adaptive_steps(curriculum, topic, lesson, wm_map, mistakes, is_ru)
        row = LessonProgress(
            user_id=user.id,
            direction=direction,
            topic_id=topic_id,
            lesson_id=lesson_id,
            status="in_progress",
            current_step_index=0,
            saved_results_json=[],
            active_steps_json=steps,
            attempts=1,
        )
        db.add(row)
        await db.flush()
    else:
        # Resume exact mid-lesson progress unless finished or explicitly restarted
        if restart or row.status == "completed" or not row.active_steps_json or row.current_step_index >= len(row.active_steps_json):
            steps = _assemble_adaptive_steps(curriculum, topic, lesson, wm_map, mistakes, is_ru)
            row.active_steps_json = steps
            row.current_step_index = 0
            row.saved_results_json = []
            row.attempts = int(row.attempts or 0) + 1
            if row.status != "completed":
                row.status = "in_progress"
        else:
            steps = list(row.active_steps_json)

    await db.commit()

    return {
        "section": {"id": sec["id"], "title": sec["title"], "accent": sec["accent"], "cefr": sec["cefr"]},
        "topic": {
            "id": topic["id"],
            "title": topic["title"],
            "title_target": topic.get("title_target", topic["title"]),
            "icon_key": topic["icon_key"],
        },
        "lesson": {
            "id": lesson["id"],
            "order": lesson["order"],
            "kind": lesson["kind"],
            "title": lesson["title"],
            "subtitle": lesson["subtitle"],
            "pass_threshold": lesson.get("pass_threshold", 0),
            "oranges_reward": lesson.get("oranges_reward", 10),
        },
        "current_step_index": int(row.current_step_index or 0),
        "saved_results": list(row.saved_results_json or []),
        "steps": [_sanitize_step_for_client(s) for s in steps],
    }


def _evaluate_answer(step: dict[str, Any], answer: Any) -> tuple[bool, str, str]:
    st_type = step.get("type", "")
    if st_type in ("vocab_intro", "grammar_intro"):
        return True, "", ""

    if st_type == "match_pairs":
        pairs = step.get("pairs", [])
        expected_map = {p["key"]: p["right"] for p in pairs}
        if isinstance(answer, dict):
            # Support {key: right_text} or {key: key}
            all_ok = len(answer) >= len(pairs) and all(
                answer.get(p["key"]) in (p["right"], p["key"]) for p in pairs
            )
            mistakes_made = int(answer.get("_mistakes", 0)) if isinstance(answer.get("_mistakes"), (int, float)) else 0
            is_correct = bool(all_ok and mistakes_made == 0)
            exp_str = ", ".join(f"{p['left']} — {p['right']}" for p in pairs)
            return is_correct, exp_str, step.get("explanation_correct" if is_correct else "explanation_wrong", "")
        return False, "", step.get("explanation_wrong", "")

    expected = str(step.get("expected", ""))
    if isinstance(answer, list):
        user_str = " ".join(str(x) for x in answer)
    else:
        user_str = str(answer or "")

    is_correct = _normalize_text(user_str) == _normalize_text(expected)
    explanation = step.get("explanation_correct" if is_correct else "explanation_wrong", "")
    return is_correct, expected, explanation


async def _update_srs_for_step(
    db: AsyncSession,
    user: User,
    direction: str,
    topic_id: str,
    lesson_id: str,
    step: dict[str, Any],
    is_correct: bool,
    user_answer_str: str,
    expected_str: str,
    explanation: str,
    curriculum: dict[str, Any],
) -> None:
    now = utcnow()
    st_type = step.get("type", "")
    words_idx = _all_words_index(curriculum)
    rules_idx = _all_rules_index(curriculum)

    # Update word mastery records
    for wk in step.get("word_keys", []):
        w_entry = words_idx.get(wk)
        if not w_entry:
            continue
        w_topic, w_obj = w_entry
        wm = await db.scalar(
            select(UserWordMastery).where(
                UserWordMastery.user_id == user.id,
                UserWordMastery.direction == direction,
                UserWordMastery.word_key == wk,
            )
        )
        if wm is None:
            wm = UserWordMastery(
                user_id=user.id,
                direction=direction,
                word_key=wk,
                topic_id=w_topic,
                word_text=w_obj["word"],
                translation=w_obj["translation"],
                mastery_score=25,
                ease_x100=250,
                interval_hours=4,
            )
            db.add(wm)
            await db.flush()

        wm.last_seen_at = now
        if st_type == "vocab_intro":
            wm.mastery_score = max(wm.mastery_score, 35)
            wm.next_review_at = now + timedelta(hours=6)
        elif is_correct:
            wm.correct_count += 1
            wm.streak += 1
            wm.mastery_score = min(100, wm.mastery_score + (22 if wm.streak >= 2 else 18))
            wm.ease_x100 = min(320, wm.ease_x100 + 10)
            if wm.streak == 1:
                wm.interval_hours = 12
            elif wm.streak == 2:
                wm.interval_hours = 36
            else:
                wm.interval_hours = min(720, int(wm.interval_hours * (wm.ease_x100 / 100.0)))
            wm.next_review_at = now + timedelta(hours=wm.interval_hours)
            # Mark prior mistakes on this word resolved!
            await db.execute(
                update(LearningMistake)
                .where(
                    LearningMistake.user_id == user.id,
                    LearningMistake.direction == direction,
                    LearningMistake.item_type == "word",
                    LearningMistake.item_key == wk,
                    LearningMistake.resolved.is_(False),
                )
                .values(resolved=True)
            )
        else:
            wm.wrong_count += 1
            wm.streak = 0
            wm.mastery_score = max(5, wm.mastery_score - 20)
            wm.ease_x100 = max(130, wm.ease_x100 - 20)
            wm.interval_hours = 1
            wm.next_review_at = now + timedelta(minutes=15)
            db.add(
                LearningMistake(
                    user_id=user.id,
                    direction=direction,
                    topic_id=topic_id,
                    lesson_id=lesson_id,
                    step_id=step.get("id", ""),
                    item_type="word",
                    item_key=wk,
                    prompt=step.get("prompt", w_obj["word"]),
                    user_answer=user_answer_str[:200],
                    expected_answer=expected_str[:200],
                    explanation=explanation[:320],
                    resolved=False,
                )
            )

    # Update grammar rule mastery records
    for rid in step.get("rule_ids", []):
        r_entry = rules_idx.get(rid)
        if not r_entry:
            continue
        r_topic, r_obj = r_entry
        gm = await db.scalar(
            select(UserGrammarMastery).where(
                UserGrammarMastery.user_id == user.id,
                UserGrammarMastery.direction == direction,
                UserGrammarMastery.rule_id == rid,
            )
        )
        if gm is None:
            gm = UserGrammarMastery(
                user_id=user.id,
                direction=direction,
                rule_id=rid,
                topic_id=r_topic,
                rule_title=r_obj["title"],
                mastery_score=30,
                interval_hours=8,
            )
            db.add(gm)
            await db.flush()

        gm.last_seen_at = now
        if st_type == "grammar_intro":
            gm.mastery_score = max(gm.mastery_score, 40)
            gm.next_review_at = now + timedelta(hours=12)
        elif is_correct:
            gm.correct_count += 1
            gm.streak += 1
            gm.mastery_score = min(100, gm.mastery_score + 20)
            gm.interval_hours = min(720, max(24, gm.interval_hours * 2))
            gm.next_review_at = now + timedelta(hours=gm.interval_hours)
            await db.execute(
                update(LearningMistake)
                .where(
                    LearningMistake.user_id == user.id,
                    LearningMistake.direction == direction,
                    LearningMistake.item_type == "grammar",
                    LearningMistake.item_key == rid,
                    LearningMistake.resolved.is_(False),
                )
                .values(resolved=True)
            )
        else:
            gm.wrong_count += 1
            gm.streak = 0
            gm.mastery_score = max(10, gm.mastery_score - 18)
            gm.interval_hours = 2
            gm.next_review_at = now + timedelta(minutes=20)
            db.add(
                LearningMistake(
                    user_id=user.id,
                    direction=direction,
                    topic_id=topic_id,
                    lesson_id=lesson_id,
                    step_id=step.get("id", ""),
                    item_type="grammar",
                    item_key=rid,
                    prompt=step.get("prompt", r_obj["title"]),
                    user_answer=user_answer_str[:200],
                    expected_answer=expected_str[:200],
                    explanation=explanation[:320],
                    resolved=False,
                )
            )


async def submit_lesson_step(
    db: AsyncSession,
    user: User,
    direction: str,
    topic_id: str,
    lesson_id: str,
    step_index: int,
    answer: Any,
) -> dict[str, Any]:
    store = get_content_store()
    curriculum = store.curriculum(direction)
    _find_topic_and_lesson(curriculum, topic_id, lesson_id)

    row = await db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == user.id,
            LessonProgress.direction == direction,
            LessonProgress.topic_id == topic_id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    if row is None or not row.active_steps_json:
        raise HTTPException(status_code=400, detail="Lesson session not started")

    steps = list(row.active_steps_json)
    if step_index < 0 or step_index >= len(steps):
        raise HTTPException(status_code=400, detail="Invalid step_index")

    step = steps[step_index]
    is_teach = step.get("type") in ("vocab_intro", "grammar_intro")
    is_correct, expected_str, explanation = _evaluate_answer(step, answer)

    user_answer_str = " ".join(str(x) for x in answer) if isinstance(answer, list) else str(answer or "")
    await _update_srs_for_step(
        db=db,
        user=user,
        direction=direction,
        topic_id=topic_id,
        lesson_id=lesson_id,
        step=step,
        is_correct=is_correct,
        user_answer_str=user_answer_str,
        expected_str=expected_str,
        explanation=explanation,
        curriculum=curriculum,
    )

    if not is_teach:
        if is_correct:
            user.total_correct_answers += 1
            user.current_streak += 1
            if user.current_streak > user.max_streak:
                user.max_streak = user.current_streak
        else:
            user.current_streak = 0
        user.last_active_at = utcnow()

    saved = [r for r in (row.saved_results_json or []) if r.get("step_index") != step_index]
    saved.append(
        {
            "step_index": step_index,
            "step_id": step.get("id", ""),
            "step_type": step.get("type", ""),
            "is_teach": is_teach,
            "is_correct": is_correct,
            "word_keys": step.get("word_keys", []),
            "rule_ids": step.get("rule_ids", []),
            "expected": expected_str,
            "explanation": explanation,
        }
    )
    row.saved_results_json = saved
    row.current_step_index = min(len(steps), max(int(row.current_step_index or 0), step_index + 1))
    await db.commit()

    return {
        "step_index": step_index,
        "is_teach": is_teach,
        "is_correct": is_correct,
        "expected": expected_str,
        "explanation": explanation,
        "next_step_index": row.current_step_index,
        "is_last_step": row.current_step_index >= len(steps),
    }


async def complete_lesson(
    db: AsyncSession,
    user: User,
    direction: str,
    topic_id: str,
    lesson_id: str,
) -> dict[str, Any]:
    store = get_content_store()
    curriculum = store.curriculum(direction)
    _, topic, lesson = _find_topic_and_lesson(curriculum, topic_id, lesson_id)
    assert lesson is not None

    row = await db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == user.id,
            LessonProgress.direction == direction,
            LessonProgress.topic_id == topic_id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    if row is None or not row.active_steps_json:
        raise HTTPException(status_code=400, detail="Lesson was not started")

    steps = list(row.active_steps_json)
    saved = list(row.saved_results_json or [])
    if len(saved) < len(steps):
        raise HTTPException(
            status_code=400,
            detail=f"Complete all lesson steps first ({len(saved)}/{len(steps)})",
        )

    graded = [r for r in saved if not r.get("is_teach")]
    correct_count = sum(1 for r in graded if r.get("is_correct"))
    wrong_count = sum(1 for r in graded if not r.get("is_correct"))
    total_graded = max(1, len(graded))
    accuracy_pct = round((correct_count / total_graded) * 100) if graded else 100

    pass_threshold = int(lesson.get("pass_threshold", 0))
    passed = accuracy_pct >= pass_threshold

    now = utcnow()
    row.last_accuracy = accuracy_pct
    row.correct_count = correct_count
    row.wrong_count = wrong_count
    was_completed_before = row.status == "completed"

    oranges_awarded = 0
    xp_awarded = 0
    stage_up = False

    if passed:
        row.status = "completed"
        row.best_accuracy = max(int(row.best_accuracy or 0), accuracy_pct)
        row.completed_at = row.completed_at or now
        row.current_step_index = len(steps)

        # Idempotent real reward (full reward on first completion, small review bonus max once per 12h)
        eco = store.economy
        daily_cap = int(eco.get("oranges", {}).get("daily_max_oranges", 120))
        usage = await get_or_create_daily_usage(db, user)

        base_oranges = int(lesson.get("oranges_reward", 10))
        if was_completed_before:
            base_oranges = max(2, base_oranges // 4)
            event_key = f"lesson_rev:{user.id}:{direction}:{topic_id}:{lesson_id}:{now.strftime('%Y%m%d%H')}"
            xp_gain = 8
        else:
            event_key = f"lesson_first:{user.id}:{direction}:{topic_id}:{lesson_id}"
            xp_gain = 22 if lesson["kind"] == "checkpoint" else 14

        existing_ev = await db.scalar(select(RewardLedger.id).where(RewardLedger.event_key == event_key))
        if existing_ev is None:
            remaining = max(0, daily_cap - usage.oranges_earned_today)
            oranges_awarded = min(base_oranges, remaining)
            if oranges_awarded > 0:
                user.oranges_balance += oranges_awarded
                usage.oranges_earned_today += oranges_awarded
                row.oranges_earned_total = int(row.oranges_earned_total or 0) + oranges_awarded
            db.add(
                RewardLedger(
                    user_id=user.id,
                    event_key=event_key,
                    oranges_delta=oranges_awarded,
                    reason="lesson_complete" if not was_completed_before else "lesson_review",
                )
            )
            pet = await get_or_create_pet(db, user)
            old_stage = pet.stage
            pet.xp += xp_gain
            pet.feed_count += 1
            pet.last_fed_at = now
            new_stage, _, _ = compute_pet_stage(pet.xp)
            pet.stage = new_stage
            stage_up = new_stage > old_stage
            xp_awarded = xp_gain
    else:
        # Checkpoint not passed: reset pointer so user can cleanly retry
        row.status = "in_progress"
        row.current_step_index = 0
        row.saved_results_json = []

    await db.flush()
    new_achievements = await check_and_unlock_achievements(db, user)
    await db.commit()

    # Build rich Stage 5 Results payload
    words_idx = _all_words_index(curriculum)
    rules_idx = _all_rules_index(curriculum)
    touched_word_keys = list(dict.fromkeys(k for r in saved for k in r.get("word_keys", [])))
    touched_rule_ids = list(dict.fromkeys(k for r in saved for k in r.get("rule_ids", [])))
    wrong_word_keys = list(dict.fromkeys(k for r in saved if not r.get("is_correct") for k in r.get("word_keys", [])))
    wrong_rule_ids = list(dict.fromkeys(k for r in saved if not r.get("is_correct") for k in r.get("rule_ids", [])))

    learned_words = [
        {"word": words_idx[k][1]["word"], "translation": words_idx[k][1]["translation"], "ipa": words_idx[k][1]["ipa"]}
        for k in touched_word_keys
        if k in words_idx
    ]
    learned_rules = [
        {"id": rid, "title": rules_idx[rid][1]["title"]}
        for rid in touched_rule_ids
        if rid in rules_idx
    ]

    recommendations: list[str] = []
    is_ru = user.ui_language == "ru"
    if wrong_word_keys:
        w_names = ", ".join(words_idx[k][1]["word"] for k in wrong_word_keys[:4] if k in words_idx)
        recommendations.append(
            f"Повтори слова, где были ошибки: {w_names} — они уже добавлены в твой адаптивный план."
            if is_ru
            else f"Review the words you missed: {w_names} — added to your adaptive review."
        )
    if wrong_rule_ids:
        r_names = ", ".join(rules_idx[k][1]["title"] for k in wrong_rule_ids[:2] if k in rules_idx)
        recommendations.append(
            f"Освежи правило: «{r_names}»."
            if is_ru
            else f"Refresh grammar rule: «{r_names}»."
        )
    if not recommendations:
        recommendations.append(
            "Безупречный результат! Можно смело переходить к следующему этапу."
            if is_ru
            else "Spotless result! You are ready for the next step."
        )

    # Recompute updated path to show topic progress & newly unlocked lesson/topic!
    updated_path = await build_learning_path(db, user, direction)
    updated_topic = next((t for s in updated_path["sections"] for t in s["topics"] if t["id"] == topic_id), None)
    next_focus = updated_path.get("current_focus")

    capybara_mood = "celebrate" if (passed and accuracy_pct >= 85) else ("happy" if passed else "thinking")

    return {
        "passed": passed,
        "pass_threshold": pass_threshold,
        "correct_count": correct_count,
        "wrong_count": wrong_count,
        "accuracy_pct": accuracy_pct,
        "learned_words": learned_words,
        "learned_rules": learned_rules,
        "recommendations": recommendations,
        "oranges_awarded": oranges_awarded,
        "oranges_balance": user.oranges_balance,
        "xp_awarded": xp_awarded,
        "stage_up": stage_up,
        "topic_title": topic["title"],
        "topic_progress_pct": updated_topic["progress_pct"] if updated_topic else 0,
        "topic_completed": bool(updated_topic and updated_topic["state"] == "completed"),
        "next_focus": next_focus,
        "capybara_mood": capybara_mood,
        "new_achievements": new_achievements,
    }

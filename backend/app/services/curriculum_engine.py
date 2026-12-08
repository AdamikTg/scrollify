"""Scrollify Structured 7-Stage Learning Engine:
- Sequential Sections -> Topics -> Multi-Lesson Path with strict server-side locks (403)
- Mandatory 7-stage pedagogy:
    1. Vocab Intro -> 2. Grammar Explanation -> 3. Real-Life Context Demo ->
    4. Primary Practice -> 5. Practical Application (incl. typed recall) ->
    6. Knowledge Checkpoint -> 7. Completion & Results
- Server-enforced NO-SKIP step progression (step_index > current_step_index -> 403),
  while preserving free backward review of unlocked explanations & words!
- Multi-context Spaced Repetition (word is NEVER mastered after 1 answer — requires >=2 correct
  recalls across >=2 distinct formats + mastery_score >= 75)
- Real-time Adaptive Difficulty (tracks response_time_ms, hints_used, mistakes; escalates fast
  learners to active recall; returns explanation card + appends new-format retry on errors)
- Diagnostic-aware Section Skill Confirmation Test ("Jump Here" >= 80%, zero hints)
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
    DiagnosticResult,
    LearningMistake,
    LessonProgress,
    RewardLedger,
    User,
    UserGrammarMastery,
    UserWordMastery,
    utcnow,
)
from backend.app.services.adaptive import get_user_declared_level
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import (
    check_and_unlock_achievements,
    compute_pet_stage,
    get_or_create_pet,
)
from backend.app.services.limits import get_or_create_daily_usage

TEACHING_STEP_TYPES = {"vocab_intro", "grammar_intro", "context_demo"}


def _normalize_text(val: str) -> str:
    s = (val or "").strip().lower()
    s = re.sub(r"[.!?,;:«»\"'’`]+", "", s)
    s = re.sub(r"\s+", " ", s)
    return s


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def is_word_truly_mastered(wm: UserWordMastery) -> bool:
    """Never consider a word mastered after a single correct answer: requires >=2 correct across >=2 formats."""
    contexts = wm.contexts_json if isinstance(wm.contexts_json, list) else []
    return bool(wm.correct_count >= 2 and len(set(contexts)) >= 2 and wm.mastery_score >= 75)


def _deterministic_shuffle(items: list[Any], seed_str: str) -> list[Any]:
    out = list(items)
    seed = int(hashlib.sha256(seed_str.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)
    rng.shuffle(out)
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


def _build_peek_words(step: dict[str, Any], words_idx: dict[str, tuple[str, dict[str, Any]]] | None) -> list[dict[str, Any]]:
    if not words_idx:
        return []
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for wk in step.get("word_keys", []):
        if wk in seen or wk not in words_idx:
            continue
        seen.add(wk)
        _, wobj = words_idx[wk]
        out.append(
            {
                "word": wobj["word"],
                "ipa": wobj.get("ipa", ""),
                "translation": wobj["translation"],
                "example": wobj.get("example", ""),
                "example_ru": wobj.get("example_ru", ""),
            }
        )
    return out


def _sanitize_step_for_client(
    step: dict[str, Any],
    is_checkpoint: bool = False,
    words_idx: dict[str, tuple[str, dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """Strip expected answers before sending steps to client, while preserving tap-to-peek word hints even on tests!"""
    st_type = step.get("type", "")
    if st_type in TEACHING_STEP_TYPES:
        return dict(step)

    strip_keys = {"expected", "explanation_correct", "explanation_wrong", "tokens", "pairs", "nudge_hint", "clue_hint"}

    out = {k: v for k, v in step.items() if k not in strip_keys}
    # Listening tasks must NEVER leak spoken target text via peek_words or dotted hints!
    if st_type == "listening_choice":
        out.pop("peek_words", None)
        out.pop("word_hints", None)
    else:
        peek = _build_peek_words(step, words_idx)
        if peek:
            out["peek_words"] = peek
            # Ensure word_hints map exists for dotted-word tap hints even on adaptive/checkpoint steps!
            wh = dict(out.get("word_hints") or {})
            for pw in peek:
                wh.setdefault(pw["word"].lower(), pw["translation"])
            out["word_hints"] = wh

    if st_type == "sentence_builder":
        tokens = step.get("tokens", [])
        out["word_bank"] = _deterministic_shuffle(tokens, f"wb:{step['id']}")
    elif st_type == "match_pairs":
        pairs = step.get("pairs", [])
        out["left_items"] = [{"id": p["key"], "text": p["left"]} for p in pairs]
        right_raw = [{"id": p["key"], "text": p["right"]} for p in pairs]
        out["right_items"] = _deterministic_shuffle(right_raw, f"mp:{step['id']}")
    return out


async def _get_effective_user_level(db: AsyncSession, user: User, direction: str) -> int:
    latest_diag = await db.scalar(
        select(DiagnosticResult)
        .where(
            DiagnosticResult.user_id == user.id,
            DiagnosticResult.direction == direction,
        )
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )
    decl = get_user_declared_level(user, direction)
    return max(decl, int(latest_diag.estimated_level)) if latest_diag else decl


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

    eff_level = await _get_effective_user_level(db, user, direction)
    lp_map, wm_map, gm_map, unresolved_mistakes = await _load_user_learning_maps(db, user, direction)
    flat_topics = _flatten_topics(curriculum)

    prev_topic_done = True
    prev_topic_title = ""
    current_assigned = False

    topic_states_by_id: dict[str, dict[str, Any]] = {}
    current_focus: dict[str, Any] | None = None
    completed_topics_count = 0
    completed_lessons_count = 0
    total_lessons_count = 0

    unresolved_topic_ids = {m.topic_id for m in unresolved_mistakes}

    for sec, topic in flat_topics:
        tid = topic["id"]
        lessons = topic.get("lessons", [])
        total_lessons_count += len(lessons)
        topic_unlocked = prev_topic_done
        topic_done = _topic_is_completed(topic, lp_map)

        # Count weak/due words in this topic for SRS forgetting-curve indicator
        due_in_topic = 0
        for w in topic.get("words", []):
            wm = wm_map.get(w["key"])
            if wm and (
                wm.mastery_score < 60
                or (_ensure_utc(wm.next_review_at) and _ensure_utc(wm.next_review_at) <= now)
            ):
                due_in_topic += 1
        if tid in unresolved_topic_ids:
            due_in_topic = max(1, due_in_topic)

        lesson_views: list[dict[str, Any]] = []
        prev_lesson_done = topic_unlocked
        prev_lesson_title = ""
        completed_in_topic = 0

        for les in lessons:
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
                if les["kind"] == "adaptive_review" and due_in_topic > 0:
                    l_state = "needs_review"
                else:
                    l_state = "completed"
                l_lock_reason = None
            elif prev_lesson_done:
                if les["kind"] == "adaptive_review" and due_in_topic > 0:
                    l_state = "needs_review"
                else:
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
            step_total = len(row.active_steps_json) if (row and row.active_steps_json) else max(len(les.get("steps", [])), 5)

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
                    "oranges_reward": les.get("oranges_reward", 10),
                    "can_resume": can_resume,
                    "resume_step": lv["resume_step"],
                    "total_steps": step_total,
                }

            prev_lesson_done = is_done
            prev_lesson_title = les["title"]

        if topic_done:
            completed_topics_count += 1
            t_state = "needs_review" if due_in_topic > 0 else "completed"
            t_lock_reason = None
        elif not topic_unlocked:
            t_state = "locked"
            t_lock_reason = (
                f"Чтобы открыть эту тему, заверши уроки и сдай проверку в теме «{prev_topic_title}» (от 70%)."
                if is_ru
                else f"Complete all lessons and pass the checkpoint in «{prev_topic_title}» (70%+) to unlock."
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
        next_lesson = next(
            (lv for lv in lesson_views if lv["state"] in ("current", "needs_review", "available")),
            lesson_views[0] if lesson_views else None,
        )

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

    # Build Sections with Guidebook & Diagnostic Skill-Confirmation ("Jump Here") support
    sections_out: list[dict[str, Any]] = []
    completed_sections_count = 0
    for sec in curriculum.get("sections", []):
        sec_topics = [topic_states_by_id[t["id"]] for t in sec.get("topics", [])]
        done_t = sum(1 for t in sec_topics if t["state"] in ("completed", "needs_review"))
        if sec_topics and done_t == len(sec_topics):
            completed_sections_count += 1
        sec_state = (
            "completed"
            if (sec_topics and done_t == len(sec_topics))
            else (
                "active"
                if any(t["state"] in ("current", "available", "needs_review") for t in sec_topics)
                else "locked"
            )
        )

        # Build Section Guidebook (all key words + grammar rules of this section)
        gb_words = []
        gb_rules = []
        for raw_tp in sec.get("topics", []):
            gb_words.extend(raw_tp.get("words", [])[:4])
            gb_rules.extend(raw_tp.get("grammar_rules", []))

        # Allow skill-confirmation skip test on locked sections (highlighted when diagnostic level >= sec order!)
        can_skip_ahead = sec_state == "locked" and int(sec["order"]) > 1
        recommended_by_diag = can_skip_ahead and eff_level >= int(sec["order"])

        sections_out.append(
            {
                "id": sec["id"],
                "order": sec["order"],
                "cefr": sec["cefr"],
                "title": sec["title"],
                "subtitle": sec["subtitle"],
                "accent": sec["accent"],
                "state": sec_state,
                "can_skip_ahead": can_skip_ahead,
                "recommended_by_diagnostic": recommended_by_diag,
                "completed_topics": done_t,
                "total_topics": len(sec_topics),
                "progress_pct": round((done_t / max(1, len(sec_topics))) * 100),
                "guidebook": {
                    "title": sec["title"],
                    "cefr": sec["cefr"],
                    "words": gb_words[:12],
                    "rules": gb_rules,
                },
                "topics": sec_topics,
            }
        )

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

    mastered_words_count = sum(1 for wm in wm_map.values() if is_word_truly_mastered(wm))
    mastered_rules_count = sum(1 for gm in gm_map.values() if gm.correct_count >= 2 and gm.mastery_score >= 70)

    return {
        "direction": direction,
        "effective_level": eff_level,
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

    if mode == "type_word" and " " not in word["word"]:
        return {
            "id": step_id,
            "stage": 5,
            "type": "type_word",
            "is_hard": True,
            "is_adaptive_review": True,
            "adaptive_badge": "Сложное задание · Без вариантов" if is_ru else "Hard Exercise · Active Recall",
            "prompt": (
                f"Напиши по памяти перевод слова «{word['translation']}»"
                if is_ru
                else f"Type from memory: «{word['translation']}»"
            ),
            "source_text": word["translation"],
            "hint_pattern": f"{word['word'][0]}{' · ' * (len(word['word']) - 1)}",
            "expected": word["word"],
            "tts_text": word["word"],
            "tts_lang": "en" if is_ru else "ru",
            "word_keys": [word["key"]],
            "explanation_correct": f"Отлично! Самостоятельное воспроизведение «{word['word']}» закрепляет слово в долговременной памяти.",
            "explanation_wrong": f"Правильное написание: «{word['word']}» ({word['ipa']}). Пример: {word['example']}",
        }

    if mode == "en_ru":
        opts = _deterministic_shuffle([word["translation"]] + ru_pool[:3], step_id)
        return {
            "id": step_id,
            "stage": 4,
            "type": "translate_en_ru",
            "is_adaptive_review": True,
            "adaptive_badge": "Повторение сложного слова" if is_ru else "Smart Review",
            "prompt": (
                f"Повторим слово «{word['word']}» — выбери верный перевод"
                if is_ru
                else f"Review: what does «{word['word']}» mean?"
            ),
            "tts_text": word["word"],
            "tts_lang": "en" if is_ru else "ru",
            "options": opts,
            "expected": word["translation"],
            "word_keys": [word["key"]],
            "explanation_correct": f"Отлично! «{word['word']}» = «{word['translation']}».",
            "explanation_wrong": f"Запомни: «{word['word']}» переводится как «{word['translation']}». Пример: {word['example']}",
        }

    opts = _deterministic_shuffle([word["word"]] + en_pool[:3], step_id)
    return {
        "id": step_id,
        "stage": 5,
        "type": "translate_ru_en",
        "is_adaptive_review": True,
        "adaptive_badge": "Повторение в новом формате" if is_ru else "New Format Review",
        "prompt": (
            f"Вспомни слово: как перевести «{word['translation']}»?"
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
    lp_map: dict[tuple[str, str], LessonProgress],
    wm_map: dict[str, UserWordMastery],
    mistakes: list[LearningMistake],
    eff_level: int,
    is_ru: bool,
) -> list[dict[str, Any]]:
    now = utcnow()
    words_idx = _all_words_index(curriculum)
    all_words = [w for _, w in words_idx.values()]

    # Compute learner's recent accuracy to calibrate Goldilocks difficulty
    completed_rows = [r for r in lp_map.values() if r.status == "completed" and r.best_accuracy > 0]
    avg_acc = (
        sum(r.best_accuracy for r in completed_rows) / len(completed_rows)
        if completed_rows
        else (88.0 if eff_level >= 3 else 75.0)
    )
    high_performer = avg_acc >= 86.0 or eff_level >= 3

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
            wm.mastery_score < 72 or (_ensure_utc(wm.next_review_at) and _ensure_utc(wm.next_review_at) <= now)
        ):
            weak_keys.append(wm.word_key)

    if lesson["kind"] == "adaptive_review":
        steps: list[dict[str, Any]] = []
        chosen_keys = list(weak_keys[:4])
        for w in topic.get("words", []):
            if len(chosen_keys) >= 4:
                break
            if w["key"] not in chosen_keys:
                chosen_keys.append(w["key"])
        modes = ["en_ru", "ru_en", "type_word", "en_ru"]
        for i, wk in enumerate(chosen_keys):
            _, wobj = words_idx[wk]
            steps.append(_build_adaptive_word_step(wobj, all_words, f"{lesson['id']}_sr_{i}_{wk}", modes[i % len(modes)], is_ru))
        if len(chosen_keys) >= 3:
            pairs = [
                {"left": words_idx[wk][1]["word"], "right": words_idx[wk][1]["translation"], "key": wk}
                for wk in chosen_keys[:4]
            ]
            steps.append(
                {
                    "id": f"{lesson['id']}_sr_pairs",
                    "stage": 4,
                    "type": "match_pairs",
                    "is_adaptive_review": True,
                    "adaptive_badge": "Закрепление повторения" if is_ru else "Consolidation",
                    "prompt": "Соедини слова из твоего повторения" if is_ru else "Match your review words",
                    "pairs": pairs,
                    "word_keys": chosen_keys[:4],
                    "explanation_correct": "Отлично! Сложные слова закреплены в новом контексте." if is_ru else "Great! Weak words reinforced.",
                    "explanation_wrong": "Оставшиеся сложные слова появятся снова через короткий интервал.",
                }
            )
        return steps

    base_steps = [dict(s) for s in lesson.get("steps", [])]

    # Skip redundant basic drills on words already solidly mastered across >=2 contexts
    if lesson["kind"] == "practice":
        filtered: list[dict[str, Any]] = []
        for st in base_steps:
            wks = st.get("word_keys", [])
            if (
                len(filtered) >= 3
                and len(wks) == 1
                and wks[0] in wm_map
                and is_word_truly_mastered(wm_map[wks[0]])
                and wm_map[wks[0]].mastery_score >= 92
            ):
                continue
            filtered.append(st)
        base_steps = filtered

        # Escalate strong / higher-level learners with an active-recall Hard Exercise!
        if high_performer:
            cand_w = next((w for w in topic.get("words", []) if " " not in w["word"] and len(w["word"]) >= 4), None)
            if cand_w:
                base_steps.append(
                    _build_adaptive_word_step(
                        cand_w, all_words, f"{lesson['id']}_hard_{cand_w['key']}", "type_word", is_ru
                    )
                )

    if lesson["kind"] in ("practice", "dialogue"):
        reinforce_keys = list(weak_keys)
        for wm in sorted(wm_map.values(), key=lambda r: (r.mastery_score, -r.wrong_count)):
            if wm.wrong_count > 0 and wm.mastery_score < 75 and wm.word_key in words_idx and wm.word_key not in reinforce_keys:
                reinforce_keys.append(wm.word_key)

        injected = 0
        for wk in reinforce_keys:
            if injected >= 2:
                break
            _, wobj = words_idx[wk]
            # Choose a format the learner hasn't yet mastered for this word!
            seen_ctx = set((wm_map.get(wk).contexts_json or []) if wk in wm_map else [])
            mode = "type_word" if ("translate_ru_en" in seen_ctx and " " not in wobj["word"]) else ("ru_en" if injected == 0 else "en_ru")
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
            detail=(lesson_view or {}).get("lock_reason") or "Сначала заверши предыдущий урок.",
        )

    eff_level = await _get_effective_user_level(db, user, direction)
    lp_map, wm_map, _, mistakes = await _load_user_learning_maps(db, user, direction)
    row = lp_map.get((topic_id, lesson_id))
    is_ru = user.ui_language == "ru"
    is_cp = lesson["kind"] == "checkpoint"

    if row is None:
        steps = _assemble_adaptive_steps(curriculum, topic, lesson, lp_map, wm_map, mistakes, eff_level, is_ru)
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
        if restart or row.status == "completed" or not row.active_steps_json or row.current_step_index >= len(row.active_steps_json):
            steps = _assemble_adaptive_steps(curriculum, topic, lesson, lp_map, wm_map, mistakes, eff_level, is_ru)
            row.active_steps_json = steps
            row.current_step_index = 0
            row.saved_results_json = []
            row.attempts = int(row.attempts or 0) + 1
            if row.status != "completed":
                row.status = "in_progress"
        else:
            steps = list(row.active_steps_json)

    await db.commit()

    # Include topic reference materials so the learner can review unlocked words/rules anytime!
    reference_sheet = {
        "words": topic.get("words", []),
        "rules": topic.get("grammar_rules", []),
    }

    words_idx = _all_words_index(curriculum)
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
        "reference": reference_sheet,
        "current_step_index": int(row.current_step_index or 0),
        "saved_results": list(row.saved_results_json or []),
        "steps": [_sanitize_step_for_client(s, is_checkpoint=is_cp, words_idx=words_idx) for s in steps],
    }


def _evaluate_answer(step: dict[str, Any], answer: Any) -> tuple[bool, str, str]:
    st_type = step.get("type", "")
    if st_type in TEACHING_STEP_TYPES:
        return True, "", ""

    if st_type == "match_pairs":
        pairs = step.get("pairs", [])
        if isinstance(answer, dict):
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
    hints_used: int,
    response_time_ms: int,
    user_answer_str: str,
    expected_str: str,
    explanation: str,
    curriculum: dict[str, Any],
) -> dict[str, Any]:
    """Updates word & grammar SRS + multi-context mastery, returning review cards when an error occurs."""
    now = utcnow()
    st_type = step.get("type", "")
    words_idx = _all_words_index(curriculum)
    rules_idx = _all_rules_index(curriculum)

    review_words: list[dict[str, Any]] = []
    review_rules: list[dict[str, Any]] = []

    fast_clean = is_correct and hints_used == 0 and (0 < response_time_ms <= 5500)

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
                contexts_json=[],
            )
            db.add(wm)
            await db.flush()

        wm.last_seen_at = now
        if st_type in TEACHING_STEP_TYPES:
            wm.mastery_score = max(wm.mastery_score, 32)
            wm.next_review_at = now + timedelta(hours=6)
        elif is_correct:
            wm.correct_count += 1
            wm.streak += 1
            contexts = list(wm.contexts_json or [])
            if st_type not in contexts:
                contexts.append(st_type)
            wm.contexts_json = contexts

            gain = 25 if fast_clean else (13 if hints_used > 0 else 19)
            # Cap score at 72 until >=2 distinct exercise contexts are passed!
            raw_next = min(100, wm.mastery_score + gain)
            if len(set(contexts)) < 2 or wm.correct_count < 2:
                raw_next = min(72, raw_next)
            wm.mastery_score = raw_next

            wm.ease_x100 = min(320, wm.ease_x100 + (12 if fast_clean else 6))
            if hints_used > 0:
                wm.interval_hours = 6
            elif wm.streak == 1:
                wm.interval_hours = 12
            elif wm.streak == 2:
                wm.interval_hours = 36
            else:
                wm.interval_hours = min(720, int(wm.interval_hours * (wm.ease_x100 / 100.0)))
            wm.next_review_at = now + timedelta(hours=wm.interval_hours)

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
            review_words.append(w_obj)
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
        if st_type in TEACHING_STEP_TYPES:
            gm.mastery_score = max(gm.mastery_score, 38)
            gm.next_review_at = now + timedelta(hours=12)
        elif is_correct:
            gm.correct_count += 1
            gm.streak += 1
            gain = 22 if fast_clean else (12 if hints_used > 0 else 18)
            gm.mastery_score = min(100, gm.mastery_score + gain)
            gm.interval_hours = min(720, max(16, gm.interval_hours * 2))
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
            review_rules.append(r_obj)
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

    return {"words": review_words, "rules": review_rules}


def _build_interactive_breakdown(
    step: dict[str, Any],
    expected_str: str,
    words_idx: dict[str, tuple[str, dict[str, Any]]],
    rules_idx: dict[str, tuple[str, dict[str, Any]]],
    is_ru: bool,
) -> dict[str, Any]:
    """Structured interactive breakdown payload (tap-to-confirm word <-> meaning + audio + live example, zero dry tables!)."""
    w_obj = None
    for wk in step.get("word_keys", []):
        if wk in words_idx:
            w_obj = words_idx[wk][1]
            break
    r_obj = None
    for rid in step.get("rule_ids", []):
        if rid in rules_idx:
            r_obj = rules_idx[rid][1]
            break

    if w_obj:
        return {
            "kind": "word_pair",
            "left": w_obj["word"],
            "ipa": w_obj.get("ipa", ""),
            "right": w_obj["translation"],
            "example_en": w_obj.get("example", ""),
            "example_ru": w_obj.get("example_ru", ""),
            "tts_text": w_obj["word"],
            "expected": expected_str,
            "tip": (
                "Нажми на связку ниже, чтобы послушать и закрепить слово"
                if is_ru
                else "Tap the pair below to listen and lock it in"
            ),
        }
    return {
        "kind": "pattern_pair",
        "left": step.get("source_text") or step.get("sentence") or (r_obj["title"] if r_obj else ""),
        "ipa": "",
        "right": expected_str,
        "example_en": step.get("tts_text") or expected_str,
        "example_ru": step.get("translation") or (r_obj["contrast_tip"] if r_obj else ""),
        "tts_text": step.get("tts_text") or expected_str,
        "expected": expected_str,
        "tip": (
            "Нажми на правильную форму ниже, чтобы запомнить её в контексте"
            if is_ru
            else "Tap the right form below to lock it in"
        ),
    }


async def submit_lesson_step(
    db: AsyncSession,
    user: User,
    direction: str,
    topic_id: str,
    lesson_id: str,
    step_index: int,
    answer: Any,
    hints_used: int = 0,
    response_time_ms: int = 0,
    attempt_num: int = 3,
) -> dict[str, Any]:
    store = get_content_store()
    curriculum = store.curriculum(direction)
    _, _, lesson = _find_topic_and_lesson(curriculum, topic_id, lesson_id)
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
        raise HTTPException(status_code=400, detail="Lesson session not started")

    steps = list(row.active_steps_json)
    if step_index < 0 or step_index >= len(steps):
        raise HTTPException(status_code=400, detail="Invalid step_index")

    # STRICT SERVER-SIDE NO-SKIP GUARD:
    # Cannot jump ahead past current_step_index! Backward review (step_index <= current_step_index) IS allowed.
    max_unlocked = int(row.current_step_index or 0)
    if step_index > max_unlocked:
        raise HTTPException(
            status_code=403,
            detail="Нельзя пропустить обязательный этап урока. Сначала заверши текущий шаг.",
        )

    step = steps[step_index]
    is_teach = step.get("type") in TEACHING_STEP_TYPES
    is_correct, expected_str, explanation = _evaluate_answer(step, answer)
    user_answer_str = " ".join(str(x) for x in answer) if isinstance(answer, list) else str(answer or "")
    words_idx = _all_words_index(curriculum)
    rules_idx = _all_rules_index(curriculum)
    is_ru = user.ui_language == "ru"

    # 3-STEP PROGRESSIVE INTERACTIVE SCAFFOLDING (NEVER spoil the full answer on attempts 1 & 2!):
    #   attempt_num == 1 -> Stage 1 Nudge (Намёк): dims wrong option + contextual nudge, lets learner retry!
    #   attempt_num == 2 -> Stage 2 Hint (Подсказка 50/50): eliminates 1 extra wrong option / gives key clue!
    #   attempt_num >= 3 -> Stage 3 Interactive Breakdown (Интерактивный разбор): records mistake + tap-to-lock!
    if not is_teach and not is_correct and step.get("type") != "match_pairs" and attempt_num < 3:
        peek = _build_peek_words(step, words_idx)
        nudge = step.get("nudge_hint") or (
            f"Попробуй ещё раз — прислушайся к звучанию или нажми на слово для подсказки."
            if is_ru
            else "Try again — listen closely or tap the word for a quick hint."
        )
        if not step.get("nudge_hint") and peek and peek[0].get("example"):
            nudge = (
                f"Посмотри на слово в живой фразе: «{peek[0]['example']}»"
                if is_ru
                else f"See it in context: «{peek[0]['example']}»"
            )

        if attempt_num == 1:
            return {
                "step_index": step_index,
                "is_teach": False,
                "is_correct": False,
                "retry_allowed": True,
                "scaffold_stage": 1,
                "nudge": nudge,
                "eliminated_option": user_answer_str,
                "peek_words": peek,
                "expected": "",
                "explanation": "",
                "total_steps": len(steps),
                "next_step_index": max_unlocked,
                "is_last_step": False,
                "streak": user.current_streak,
            }

        # Attempt 2: Strong interactive hint (50/50 elimination on choice cards, first token on builder, prefix on type_word)
        raw_opts: list[str] = []
        if step.get("options"):
            raw_opts = [str(o) for o in step["options"]]
        elif step.get("image_options"):
            raw_opts = [str(o["value"]) for o in step["image_options"]]

        extra_elim = ""
        norm_exp = _normalize_text(expected_str)
        norm_user = _normalize_text(user_answer_str)
        for o in raw_opts:
            if _normalize_text(o) != norm_exp and _normalize_text(o) != norm_user:
                extra_elim = o
                break

        clue = step.get("clue_hint") or ""
        if not clue and peek and peek[0].get("example_ru"):
            clue = (
                f"Контекст: «{peek[0]['example_ru']}». Мы убрали лишний вариант — выбери из оставшихся!"
                if is_ru
                else f"Context: «{peek[0]['example_ru']}». Extra distractor removed — choose from the remaining!"
            )
        elif not clue:
            clue = (
                "Мы убрали лишний вариант, чтобы сузить выбор. Попробуй ещё раз!"
                if is_ru
                else "We narrowed down the choices. Try once more!"
            )

        first_token_hint = ""
        letter_hint = ""
        if step.get("type") == "sentence_builder" and step.get("tokens"):
            first_token_hint = str(step["tokens"][0])
        elif step.get("type") == "type_word" and expected_str:
            prefix = expected_str[: min(2, max(1, len(expected_str) - 1))]
            letter_hint = f"{prefix}{'·' * max(1, len(expected_str) - len(prefix))}"

        return {
            "step_index": step_index,
            "is_teach": False,
            "is_correct": False,
            "retry_allowed": True,
            "scaffold_stage": 2,
            "clue": clue,
            "eliminated_option": user_answer_str,
            "extra_eliminated_option": extra_elim,
            "first_token_hint": first_token_hint,
            "letter_hint": letter_hint,
            "peek_words": peek,
            "expected": "",
            "explanation": "",
            "total_steps": len(steps),
            "next_step_index": max_unlocked,
            "is_last_step": False,
            "streak": user.current_streak,
        }

    review_material = await _update_srs_for_step(
        db=db,
        user=user,
        direction=direction,
        topic_id=topic_id,
        lesson_id=lesson_id,
        step=step,
        is_correct=is_correct,
        hints_used=max(0, int(hints_used or 0)),
        response_time_ms=max(0, int(response_time_ms or 0)),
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

    # On error during non-checkpoint lessons: dynamically append 1 remediation exercise in a NEW format
    # (capped at max 2 appended retries per lesson so lessons stay crisp and bounded!)
    appended_step_for_client = None
    existing_retries = sum(1 for s in steps if s.get("is_error_retry"))
    if (
        not is_teach
        and not is_correct
        and lesson["kind"] != "checkpoint"
        and not step.get("is_error_retry")
        and existing_retries < 2
        and step.get("word_keys")
    ):
        words_idx = _all_words_index(curriculum)
        wk0 = step["word_keys"][0]
        if wk0 in words_idx:
            all_words = [w for _, w in words_idx.values()]
            _, wobj = words_idx[wk0]
            new_mode = "ru_en" if step.get("type") == "translate_en_ru" else "en_ru"
            retry_step = _build_adaptive_word_step(
                wobj,
                all_words,
                f"{step['id']}_retry_{existing_retries}",
                new_mode,
                user.ui_language == "ru",
            )
            retry_step["is_error_retry"] = True
            retry_step["adaptive_badge"] = (
                "Закрепим ошибку" if user.ui_language == "ru" else "Fix Mistake"
            )
            steps.append(retry_step)
            row.active_steps_json = steps
            appended_step_for_client = _sanitize_step_for_client(retry_step, is_checkpoint=False, words_idx=words_idx)

    saved = [r for r in (row.saved_results_json or []) if r.get("step_index") != step_index]
    saved.append(
        {
            "step_index": step_index,
            "step_id": step.get("id", ""),
            "step_type": step.get("type", ""),
            "is_teach": is_teach,
            "is_correct": is_correct,
            "hints_used": max(0, int(hints_used or 0)),
            "response_time_ms": max(0, int(response_time_ms or 0)),
            "word_keys": step.get("word_keys", []),
            "rule_ids": step.get("rule_ids", []),
            "expected": expected_str,
            "explanation": explanation,
        }
    )
    row.saved_results_json = saved
    row.current_step_index = min(len(steps), max(max_unlocked, step_index + 1))
    await db.commit()

    interactive_breakdown = (
        _build_interactive_breakdown(step, expected_str, words_idx, rules_idx, is_ru)
        if (not is_teach and not is_correct)
        else None
    )

    return {
        "step_index": step_index,
        "is_teach": is_teach,
        "is_correct": is_correct,
        "retry_allowed": False,
        "scaffold_stage": 0 if is_correct else 3,
        "expected": expected_str,
        "explanation": explanation,
        "interactive_breakdown": interactive_breakdown,
        "review_material": review_material if not is_correct else None,
        "appended_step": appended_step_for_client,
        "total_steps": len(steps),
        "next_step_index": row.current_step_index,
        "is_last_step": row.current_step_index >= len(steps),
        "streak": user.current_streak,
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
            detail=f"Нельзя завершить урок до выполнения всех этапов ({len(saved)}/{len(steps)})",
        )

    # Score original core graded steps (plus any error retries)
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
        row.status = "in_progress"
        row.current_step_index = 0
        row.saved_results_json = []

    await db.flush()
    new_achievements = await check_and_unlock_achievements(db, user)
    await db.commit()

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
            f"Повтори слова, где были ошибки: {w_names} — они добавлены в твоё интервальное повторение."
            if is_ru
            else f"Review the words you missed: {w_names} — scheduled for spaced repetition."
        )
    if wrong_rule_ids:
        r_names = ", ".join(rules_idx[k][1]["title"] for k in wrong_rule_ids[:2] if k in rules_idx)
        recommendations.append(f"Освежи правило: «{r_names}»." if is_ru else f"Refresh rule: «{r_names}».")
    if not recommendations:
        recommendations.append(
            "Безупречный результат! Следующий урок открыт."
            if is_ru
            else "Spotless result! Next lesson unlocked."
        )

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
        "topic_completed": bool(updated_topic and updated_topic["state"] in ("completed", "needs_review")),
        "next_focus": next_focus,
        "capybara_mood": capybara_mood,
        "new_achievements": new_achievements,
    }


def _collect_section_placement_questions(curriculum: dict[str, Any], target_section_id: str) -> tuple[dict[str, Any], list[dict[str, Any]], list[tuple[str, str]]]:
    """Collects 6 zero-hint checkpoint questions from sections preceding target_section_id."""
    sections = curriculum.get("sections", [])
    target_sec = next((s for s in sections if s["id"] == target_section_id), None)
    if not target_sec or int(target_sec["order"]) <= 1:
        raise HTTPException(status_code=400, detail="Этот раздел уже открыт с самого начала.")

    prereq_checkpoints: list[tuple[str, str]] = []
    candidate_steps: list[dict[str, Any]] = []
    for sec in sections:
        if int(sec["order"]) >= int(target_sec["order"]):
            break
        for tp in sec.get("topics", []):
            cp = next((l for l in tp.get("lessons", []) if l["kind"] == "checkpoint"), None)
            if cp:
                prereq_checkpoints.append((tp["id"], cp["id"]))
                for st in cp.get("steps", [])[:2]:
                    candidate_steps.append(dict(st))

    chosen = candidate_steps[:6]
    return target_sec, chosen, prereq_checkpoints


async def start_section_placement_test(
    db: AsyncSession, user: User, direction: str, section_id: str
) -> dict[str, Any]:
    curriculum = get_content_store().curriculum(direction)
    target_sec, steps, _ = _collect_section_placement_questions(curriculum, section_id)
    return {
        "section_id": target_sec["id"],
        "section_title": target_sec["title"],
        "cefr": target_sec["cefr"],
        "pass_threshold": 80,
        "steps": [_sanitize_step_for_client(s, is_checkpoint=True) for s in steps],
    }


async def submit_section_placement_test(
    db: AsyncSession,
    user: User,
    direction: str,
    section_id: str,
    answers: list[Any],
) -> dict[str, Any]:
    curriculum = get_content_store().curriculum(direction)
    target_sec, steps, prereq_checkpoints = _collect_section_placement_questions(curriculum, section_id)
    if len(answers) < len(steps):
        raise HTTPException(status_code=400, detail="Ответь на все вопросы проверочного теста.")

    correct = 0
    details = []
    for i, st in enumerate(steps):
        ok, exp, expl = _evaluate_answer(st, answers[i])
        if ok:
            correct += 1
        details.append({"step_id": st["id"], "is_correct": ok, "expected": exp, "explanation": expl})

    accuracy = round((correct / max(1, len(steps))) * 100)
    passed = accuracy >= 80
    now = utcnow()

    if passed:
        # Unlock preceding topic checkpoints as skill-verified!
        for tid, lid in prereq_checkpoints:
            row = await db.scalar(
                select(LessonProgress).where(
                    LessonProgress.user_id == user.id,
                    LessonProgress.direction == direction,
                    LessonProgress.topic_id == tid,
                    LessonProgress.lesson_id == lid,
                )
            )
            if row is None:
                db.add(
                    LessonProgress(
                        user_id=user.id,
                        direction=direction,
                        topic_id=tid,
                        lesson_id=lid,
                        status="completed",
                        best_accuracy=accuracy,
                        last_accuracy=accuracy,
                        correct_count=correct,
                        wrong_count=len(steps) - correct,
                        attempts=1,
                        completed_at=now,
                    )
                )
            else:
                row.status = "completed"
                row.best_accuracy = max(int(row.best_accuracy or 0), accuracy)
                row.completed_at = row.completed_at or now
        await db.commit()

    updated_path = await build_learning_path(db, user, direction)
    return {
        "passed": passed,
        "accuracy_pct": accuracy,
        "pass_threshold": 80,
        "correct_count": correct,
        "wrong_count": len(steps) - correct,
        "section_id": target_sec["id"],
        "section_title": target_sec["title"],
        "details": details,
        "next_focus": updated_path.get("current_focus"),
    }

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import get_settings
from backend.app.models import DiagnosticResult, MaterialProgress, SavedMaterial, User, utcnow
from backend.app.services.content_loader import get_content_store


EASING_MOODS = {"tired", "angry", "bad"}

LEVEL_CEFR = {
    1: ("A1", "Новичок", "Beginner"),
    2: ("A2", "Любитель", "Elementary"),
    3: ("B1", "Средний", "Intermediate"),
    4: ("B2+", "Лучший", "Upper-Intermediate"),
}


def get_user_declared_level(user: User, direction: str) -> int:
    return user.declared_level_ru_en if direction == "ru_en" else user.declared_level_en_ru


def set_user_declared_level(user: User, direction: str, level: int) -> None:
    clamped = max(1, min(4, int(level)))
    if direction == "ru_en":
        user.declared_level_ru_en = clamped
    else:
        user.declared_level_en_ru = clamped


def select_next_diagnostic_question(
    direction: str,
    answered: list[dict],
    starting_level: int = 1,
) -> dict | None:
    """
    Adaptive 10-question diagnostic selector:
    - Adjusts difficulty dynamically based on recent answers (+1 on correct, -1 on wrong).
    - Ensures balanced coverage across vocabulary, grammar, reading, and listening.
    """
    if len(answered) >= 10:
        return None

    bank = get_content_store().diagnostic_bank(direction)
    asked_ids = {a["question_id"] for a in answered}
    remaining = [q for q in bank if q["id"] not in asked_ids]
    if not remaining:
        return None

    # Compute current adaptive target difficulty (1..4)
    target_diff = max(1, min(4, starting_level))
    for ans in answered:
        if ans.get("is_correct"):
            target_diff = min(4, target_diff + 1)
        else:
            target_diff = max(1, target_diff - 1)

    # Prefer least-tested skill to guarantee all 4 skills are assessed
    skill_counts = {"vocabulary": 0, "grammar": 0, "reading": 0, "listening": 0}
    for ans in answered:
        sk = ans.get("skill")
        if sk in skill_counts:
            skill_counts[sk] += 1

    def score_candidate(q: dict) -> tuple[int, int, str]:
        diff_dist = abs(int(q.get("difficulty", 1)) - target_diff)
        sk_count = skill_counts.get(q.get("skill", "vocabulary"), 0)
        return (diff_dist, sk_count, q["id"])

    remaining.sort(key=score_candidate)
    return remaining[0]


def evaluate_diagnostic(
    direction: str,
    answers: list[dict],
    declared_level: int = 1,
) -> dict:
    """Produce honest preliminary assessment (never claiming absolute fluency from 10 questions)."""
    store = get_content_store()
    topics_map = {t["id"]: t for t in store.topics(direction)}
    skills_totals: dict[str, list[int]] = {
        "vocabulary": [0, 0],
        "grammar": [0, 0],
        "reading": [0, 0],
        "listening": [0, 0],
    }
    topic_mistakes: dict[str, int] = {}
    weighted_points = 0.0
    max_weighted = 0.0

    for ans in answers:
        sk = ans.get("skill", "vocabulary")
        diff = int(ans.get("difficulty", 1))
        ok = bool(ans.get("is_correct"))
        weight = 0.7 + 0.35 * diff
        max_weighted += weight
        if ok:
            weighted_points += weight
        else:
            tid = ans.get("topic_id")
            if tid:
                topic_mistakes[tid] = topic_mistakes.get(tid, 0) + 1

        if sk in skills_totals:
            skills_totals[sk][1] += 1
            if ok:
                skills_totals[sk][0] += 1

    skills_scores: dict[str, int] = {}
    for sk, (corr, tot) in skills_totals.items():
        skills_scores[sk] = round((corr / tot) * 100) if tot > 0 else 50

    ratio = (weighted_points / max_weighted) if max_weighted > 0 else 0.0
    if ratio >= 0.82:
        estimated = 4
    elif ratio >= 0.60:
        estimated = 3
    elif ratio >= 0.35:
        estimated = 2
    else:
        estimated = 1

    # Blend gently with declared level if sample is tiny
    if len(answers) < 5:
        estimated = round((estimated + declared_level) / 2)

    cefr, label_ru, label_en = LEVEL_CEFR.get(estimated, LEVEL_CEFR[1])

    is_ru = direction == "ru_en"
    skill_names = {
        "vocabulary": ("Словарный запас", "Vocabulary"),
        "grammar": ("Грамматика", "Grammar"),
        "reading": ("Понимание и чтение", "Reading & Comprehension"),
        "listening": ("Восприятие на слух", "Listening"),
    }

    sorted_skills = sorted(skills_scores.items(), key=lambda kv: kv[1], reverse=True)
    strengths = [
        skill_names[k][0] if is_ru else skill_names[k][1]
        for k, v in sorted_skills
        if v >= 60
    ][:2]
    if not strengths:
        top_k = sorted_skills[0][0]
        strengths = [skill_names[top_k][0] if is_ru else skill_names[top_k][1]]

    # Recommended topics: missed topics first, then level-appropriate foundational topics
    rec_topic_ids = [t for t, _ in sorted(topic_mistakes.items(), key=lambda x: -x[1])]
    for t in store.topics(direction):
        if t.get("tier", 1) >= 1 and t["id"] not in rec_topic_ids:
            if int(t.get("level_min", 1)) <= estimated + 1:
                rec_topic_ids.append(t["id"])
        if len(rec_topic_ids) >= 5:
            break

    recommended_topics = []
    for tid in rec_topic_ids[:4]:
        t = topics_map.get(tid)
        if t:
            recommended_topics.append(
                {
                    "id": tid,
                    "title": t.get("title_ru") if is_ru else t.get("title_en"),
                    "icon_key": t.get("icon_key", tid),
                }
            )

    route = [
        {
            "step": idx + 1,
            "topic_id": rt["id"],
            "title": rt["title"],
            "focus": (
                "Знакомство со словами и контекстом"
                if idx == 0
                else ("Закрепление в диалогах и тестах" if idx == 1 else "Грамматика и уверенное повторение")
            )
            if is_ru
            else (
                "Introduce core words & context"
                if idx == 0
                else ("Reinforce via dialogues & quizzes" if idx == 1 else "Grammar & adaptive recall")
            ),
        }
        for idx, rt in enumerate(recommended_topics[:3])
    ]

    note = (
        "Это предварительная оценка по 10 вопросам — Scrollify будет постепенно уточнять твой уровень во время обучения."
        if is_ru
        else "This is an initial estimate from 10 questions — Scrollify will keep refining your level as you learn."
    )

    return {
        "estimated_level": estimated,
        "cefr_label": cefr,
        "level_label": label_ru if is_ru else label_en,
        "skills": skills_scores,
        "strengths": strengths,
        "recommended_topics": recommended_topics,
        "route": route,
        "preliminary_note": note,
        "correct_count": sum(1 for a in answers if a.get("is_correct")),
        "total_questions": len(answers),
    }


STAGE_LABELS = {
    1: ("Новые слова", "New Words"),
    2: ("Грамматика", "Grammar Rule"),
    3: ("Примеры в контексте", "Usage Examples"),
    4: ("Простая тренировка", "Basic Practice"),
    5: ("Интерактивная практика", "Interactive Practice"),
    6: ("Итоговая проверка", "Final Check"),
}

TEACHING_FORMATS = {"word_intro", "grammar_card"}


def get_card_stage(card: dict) -> int:
    """Return canonical pedagogical stage (1..6) for a learning card."""
    explicit = card.get("learning_stage")
    if isinstance(explicit, int) and 1 <= explicit <= 6:
        return explicit
    fmt = card.get("format", "word_intro")
    if fmt == "word_intro":
        return 1
    if fmt == "grammar_card":
        return 3 if card.get("card_role") == "usage_examples" else 2
    if fmt in ("image_guess_mcq", "two_columns"):
        return 4
    if fmt in ("chat_dialogue", "sentence_builder", "image_guess_input"):
        return 5
    return 6 if card.get("card_role") == "final_check" else 4


def _is_teaching_card(card: dict) -> bool:
    return card.get("format") in TEACHING_FORMATS or get_card_stage(card) <= 3


def _compute_topic_stats(
    topic_cards: list[dict],
    prog_map: dict[str, MaterialProgress],
    now: datetime,
) -> dict:
    total = len(topic_cards)
    seen = 0
    teaching_total = 0
    teaching_done = 0
    graded_total = 0
    graded_mastered = 0
    needs_review_count = 0
    active_stage = 6

    for m in topic_cards:
        p = prog_map.get(m["id"])
        is_teach = _is_teaching_card(m)
        stage = get_card_stage(m)
        if is_teach:
            teaching_total += 1
        else:
            graded_total += 1

        card_done = False
        if p:
            if p.seen_count > 0 or p.attempts_count > 0:
                seen += 1
            if is_teach:
                if p.seen_count > 0:
                    teaching_done += 1
                    card_done = True
            else:
                if p.is_mastered:
                    graded_mastered += 1
                    card_done = True
                if p.wrong_count > p.correct_count:
                    needs_review_count += 1
                elif p.next_review_at:
                    nra = p.next_review_at.replace(tzinfo=timezone.utc) if p.next_review_at.tzinfo is None else p.next_review_at
                    if nra <= now and p.attempts_count > 0:
                        needs_review_count += 1
        if not card_done and stage < active_stage:
            active_stage = stage

    completed_steps = teaching_done + graded_mastered
    progress_pct = round((completed_steps / total) * 100) if total > 0 else 0
    is_completed = (
        (graded_total > 0 and (graded_mastered / graded_total) >= 0.75)
        or (graded_total == 0 and total > 0 and teaching_done >= total)
    )
    return {
        "total": total,
        "seen": seen,
        "teaching_total": teaching_total,
        "teaching_done": teaching_done,
        "graded_total": graded_total,
        "graded_mastered": graded_mastered,
        "completed_steps": completed_steps,
        "needs_review_count": needs_review_count,
        "progress_pct": progress_pct,
        "is_completed": is_completed,
        "current_stage": 6 if is_completed else active_stage,
    }


def _order_topic_cards_pedagogically(
    topic_cards: list[dict],
    prog_map: dict[str, MaterialProgress],
    effective_level: int,
    easing_active: bool,
    now: datetime,
    include_completed_tail: bool = True,
) -> list[dict]:
    """
    Enforce strict 6-stage pedagogical sequence inside a topic:
      1. New words (word_intro)
      2. Grammar rules (grammar_card)
      3. Usage examples (usage_examples)
      4. Basic practice (two_columns, image_guess_mcq, intro standard_quiz)
      5. Interactive practice (chat_dialogue, sentence_builder, image_guess_input)
      6. Final knowledge check (final_check)

    Users always study stages 1-3 before stages 4-6. Mistakes resurface for remediation
    (with teaching refreshers when wrong_count >= 2) before the Stage 6 final check.
    """
    by_id = {m["id"]: m for m in topic_cards}
    unseen_teach: list[dict] = []
    seen_teach: list[dict] = []
    active_practice_4: list[dict] = []
    active_practice_5: list[dict] = []
    active_final_6: list[dict] = []
    mastered_tail: list[dict] = []

    def is_due(p: MaterialProgress | None) -> bool:
        if not p or not p.next_review_at:
            return False
        nra = p.next_review_at.replace(tzinfo=timezone.utc) if p.next_review_at.tzinfo is None else p.next_review_at
        return nra <= now

    for m in topic_cards:
        stage = get_card_stage(m)
        p = prog_map.get(m["id"])
        if _is_teaching_card(m):
            if p and p.seen_count > 0:
                seen_teach.append(m)
            else:
                unseen_teach.append(m)
        else:
            if p and p.is_mastered and not is_due(p):
                mastered_tail.append(m)
            elif stage == 4:
                active_practice_4.append(m)
            elif stage == 5:
                active_practice_5.append(m)
            else:
                active_final_6.append(m)

    # Strict Stage 1 -> 2 -> 3 sort for unseen teaching cards
    unseen_teach.sort(key=lambda m: (get_card_stage(m), int(m.get("difficulty", 1)), m["id"]))

    # Practice priority inside Stage 4 and Stage 5: mistakes & due reviews first, then difficulty fit
    def practice_sort_key(m: dict) -> tuple:
        p = prog_map.get(m["id"])
        wrong_boost = -(p.wrong_count if (p and not p.is_mastered) else 0)
        due_boost = 0 if is_due(p) else 1
        diff_dist = abs(int(m.get("difficulty", 1)) - effective_level)
        fmt = m.get("format", "")
        easing_pen = 0
        if easing_active and fmt in ("image_guess_input", "sentence_builder"):
            easing_pen = 2
        return (due_boost, wrong_boost, easing_pen, diff_dist, m["id"])

    active_practice_4.sort(key=practice_sort_key)
    active_practice_5.sort(key=practice_sort_key)
    active_final_6.sort(key=practice_sort_key)

    ordered: list[dict] = []
    added: set[str] = set()

    def push(card: dict) -> None:
        if card["id"] not in added:
            ordered.append(card)
            added.add(card["id"])

    # 1..3: Unseen learning cards strictly first
    for m in unseen_teach:
        push(m)

    # 4..5: Basic practice -> Interactive practice (re-surface prereq/grammar if user struggled >= 2 times)
    grammar_ref = next((m for m in seen_teach if get_card_stage(m) == 2), None)
    for m in active_practice_4 + active_practice_5:
        p = prog_map.get(m["id"])
        if p and p.wrong_count >= 2 and not p.is_mastered:
            prereq_id = m.get("intro_prereq_id")
            if prereq_id and prereq_id in by_id:
                push(by_id[prereq_id])
            elif grammar_ref:
                push(grammar_ref)
        push(m)

    # 6: Final knowledge check always closes the topic
    for m in active_final_6:
        push(m)

    if include_completed_tail:
        seen_teach.sort(key=lambda m: (get_card_stage(m), m["id"]))
        mastered_tail.sort(key=lambda m: (get_card_stage(m), m["id"]))
        for m in seen_teach:
            push(m)
        for m in mastered_tail:
            push(m)

    return ordered


async def build_adaptive_feed(
    db: AsyncSession,
    user: User,
    direction: str,
    mood_today: str | None = None,
    topic_id: str | None = None,
    limit: int = 30,
    now_utc: datetime | None = None,
) -> list[dict]:
    """
    Build a structured, topic-coherent 6-stage educational feed:
    - Guides the user sequentially through their current active topic (Stages 1 -> 6)
      before advancing to the next unlocked topic.
    - Respects mood easing (tired/angry/bad) without altering base level.
    - Adapts to user mistakes by resurfacing due items & teaching refreshers before Stage 6.
    - Synchronizes directly with Materials topic progress states.
    """
    now = now_utc or utcnow()
    store = get_content_store()
    settings = get_settings()
    topics_list = store.topics(direction)
    topic_meta = {t["id"]: t for t in topics_list}
    all_materials = store.materials(direction)
    if not settings.enable_image_quiz_cards:
        all_materials = [
            m for m in all_materials
            if m.get("format") not in ("image_guess_mcq", "image_guess_input")
        ]

    # Load user's progress map for this direction (strictly isolated EN vs RU)
    prog_rows = (
        await db.scalars(
            select(MaterialProgress).where(
                MaterialProgress.user_id == user.id,
                MaterialProgress.direction == direction,
            )
        )
    ).all()
    prog_map: dict[str, MaterialProgress] = {p.material_id: p for p in prog_rows}

    saved_ids = set(
        (
            await db.scalars(
                select(SavedMaterial.material_id).where(
                    SavedMaterial.user_id == user.id,
                    SavedMaterial.direction == direction,
                )
            )
        ).all()
    )

    # Determine effective difficulty (diagnostic > declared), softened gently if mood is tough
    latest_diag = await db.scalar(
        select(DiagnosticResult)
        .where(
            DiagnosticResult.user_id == user.id,
            DiagnosticResult.direction == direction,
        )
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )
    base_level = latest_diag.estimated_level if latest_diag else get_user_declared_level(user, direction)
    weak_topics: set[str] = set()
    if latest_diag and isinstance(latest_diag.recommended_topics_json, list):
        for rt in latest_diag.recommended_topics_json:
            if isinstance(rt, dict) and "id" in rt:
                weak_topics.add(rt["id"])

    topic_errors: dict[str, int] = {}
    for p in prog_rows:
        if p.wrong_count > p.correct_count:
            topic_errors[p.topic_id] = topic_errors.get(p.topic_id, 0) + (p.wrong_count - p.correct_count)
    for tid, errs in topic_errors.items():
        if errs >= 2:
            weak_topics.add(tid)

    easing_active = mood_today in EASING_MOODS
    effective_level = max(1, base_level - 1) if easing_active else base_level

    mats_by_topic: dict[str, list[dict]] = {}
    for m in all_materials:
        mats_by_topic.setdefault(m["topic_id"], []).append(m)

    # Determine ordered topic queue
    if topic_id:
        ordered_topic_ids = [topic_id]
        for t in topics_list:
            if t.get("parent_id") == topic_id and t["id"] not in ordered_topic_ids:
                ordered_topic_ids.append(t["id"])
        ordered_topic_ids = [tid for tid in ordered_topic_ids if mats_by_topic.get(tid)]
        if not ordered_topic_ids:
            ordered_topic_ids = [t["id"] for t in topics_list if t.get("tier", 1) > 0 and mats_by_topic.get(t["id"])]
    else:
        curriculum_topics = [t for t in topics_list if t.get("tier", 1) > 0 and mats_by_topic.get(t["id"])]
        topic_stats_map = {
            t["id"]: _compute_topic_stats(mats_by_topic[t["id"]], prog_map, now)
            for t in curriculum_topics
        }

        def topic_priority_key(idx_t: tuple[int, dict]) -> tuple:
            idx, t = idx_t
            tid = t["id"]
            st = topic_stats_map[tid]
            lvl_min = int(t.get("level_min", 1))
            in_prog = st["seen"] > 0 and not st["is_completed"]
            needs_rev = st["needs_review_count"] >= 2 and st["seen"] > 0
            is_weak = tid in weak_topics
            is_unlocked = lvl_min <= base_level + 1 or t.get("tier", 1) <= 1

            if in_prog:
                band = 0
            elif needs_rev:
                band = 1
            elif is_weak and not st["is_completed"] and is_unlocked:
                band = 2
            elif not st["is_completed"] and is_unlocked:
                band = 3
            elif not st["is_completed"]:
                band = 4
            else:
                band = 5
            return (band, lvl_min, t.get("tier", 1), idx)

        ordered_topic_ids = [
            t["id"]
            for _, t in sorted(enumerate(curriculum_topics), key=topic_priority_key)
        ]

    # Assemble cards sequentially topic-by-topic with strict 1 -> 6 progression inside each topic
    ordered: list[dict] = []
    added_ids: set[str] = set()
    deferred_review: list[dict] = []

    for tid in ordered_topic_ids:
        t_cards = mats_by_topic.get(tid, [])
        if not t_cards:
            continue
        if topic_id:
            seq = _order_topic_cards_pedagogically(
                t_cards, prog_map, effective_level, easing_active, now, include_completed_tail=True
            )
            for m in seq:
                if m["id"] not in added_ids:
                    ordered.append(m)
                    added_ids.add(m["id"])
        else:
            active_seq = _order_topic_cards_pedagogically(
                t_cards, prog_map, effective_level, easing_active, now, include_completed_tail=False
            )
            full_seq = _order_topic_cards_pedagogically(
                t_cards, prog_map, effective_level, easing_active, now, include_completed_tail=True
            )
            active_ids = {m["id"] for m in active_seq}
            for m in active_seq:
                if m["id"] not in added_ids:
                    ordered.append(m)
                    added_ids.add(m["id"])
            for m in full_seq:
                if m["id"] not in active_ids:
                    deferred_review.append(m)
        if len(ordered) >= limit:
            break

    if len(ordered) < limit:
        for m in deferred_review:
            if m["id"] not in added_ids:
                ordered.append(m)
                added_ids.add(m["id"])
            if len(ordered) >= limit:
                break

    ordered = ordered[:limit]

    # Compute live per-topic progress for enriched cards
    topic_pct_cache: dict[str, int] = {}
    enriched = []
    for m in ordered:
        tid = m["topic_id"]
        if tid not in topic_pct_cache:
            topic_pct_cache[tid] = _compute_topic_stats(mats_by_topic.get(tid, []), prog_map, now)["progress_pct"]
        p = prog_map.get(m["id"])
        stage = get_card_stage(m)
        lbl_ru, lbl_en = STAGE_LABELS.get(stage, STAGE_LABELS[1])
        tmeta = topic_meta.get(tid, {})
        enriched.append(
            {
                **m,
                "learning_stage": stage,
                "stage_label_ru": lbl_ru,
                "stage_label_en": lbl_en,
                "topic_title_ru": tmeta.get("title_ru", ""),
                "topic_title_en": tmeta.get("title_en", ""),
                "topic_progress_pct": topic_pct_cache[tid],
                "is_saved": m["id"] in saved_ids,
                "mastery_score": p.mastery_score if p else 0,
                "is_mastered": p.is_mastered if p else False,
                "seen_count": p.seen_count if p else 0,
                "easing_active": easing_active,
            }
        )
    return enriched


def update_material_mastery(
    progress: MaterialProgress,
    is_correct: bool,
    hints_used: int,
    now_utc: datetime | None = None,
) -> None:
    """
    Distinguish passive viewing from real mastery:
    - Viewing a card alone NEVER sets `is_mastered=True`.
    - Answering correctly without full hints raises mastery & schedules adaptive review further out.
    - Answering wrong lowers streak & brings the material back sooner.
    """
    now = now_utc or utcnow()
    progress.attempts_count += 1
    progress.hints_used_total += max(0, hints_used)
    progress.last_seen_at = now

    if is_correct:
        progress.correct_count += 1
        if hints_used == 0 and progress.wrong_count == 0:
            progress.consecutive_correct += 1
            gain = 80
        elif hints_used == 0:
            progress.consecutive_correct += 1
            gain = 55 if progress.consecutive_correct >= 2 else 45
        elif hints_used == 1:
            progress.consecutive_correct += 1
            gain = 40
        else:
            gain = 20
        progress.mastery_score = min(100, progress.mastery_score + gain)
        if progress.mastery_score >= 80 and (
            progress.correct_count >= 2 or (hints_used == 0 and progress.wrong_count == 0)
        ):
            progress.is_mastered = True
            hours = min(168, 36 * (2 ** min(2, max(0, progress.consecutive_correct - 1))))
        else:
            hours = 6
        progress.next_review_at = now + timedelta(hours=hours)
    else:
        progress.wrong_count += 1
        progress.consecutive_correct = 0
        progress.mastery_score = max(0, progress.mastery_score - 25)
        progress.is_mastered = False
        progress.next_review_at = now + timedelta(minutes=10)


async def compute_topic_map_states(
    db: AsyncSession,
    user: User,
    direction: str,
) -> list[dict]:
    """
    Compute the 5 visual states for every circle on the radial "Кружочки" knowledge map:
    - not_started ("Ещё не изученная")
    - available ("Доступная для изучения")
    - in_progress ("Изучается сейчас")
    - completed ("Пройденная")
    - needs_review ("Требующая повторения")
    """
    now = utcnow()
    store = get_content_store()
    topics = store.topics(direction)
    materials = store.materials(direction)
    declared = get_user_declared_level(user, direction)

    settings = get_settings()
    if not settings.enable_image_quiz_cards:
        materials = [
            m for m in materials
            if m.get("format") not in ("image_guess_mcq", "image_guess_input")
        ]

    mats_by_topic: dict[str, list[dict]] = {}
    for m in materials:
        mats_by_topic.setdefault(m["topic_id"], []).append(m)

    prog_rows = (
        await db.scalars(
            select(MaterialProgress).where(
                MaterialProgress.user_id == user.id,
                MaterialProgress.direction == direction,
            )
        )
    ).all()
    prog_map = {p.material_id: p for p in prog_rows}

    result = []
    for t in topics:
        tid = t["id"]
        # Tier 0 hub aggregates all materials; Tier 1/2 compute their own exact learning progress
        if t.get("tier", 1) == 0:
            t_mats = list(materials)
        else:
            t_mats = list(mats_by_topic.get(tid, []))

        st = _compute_topic_stats(t_mats, prog_map, now)
        total = st["total"]
        seen = st["seen"]
        mastered = st["graded_mastered"]
        progress_pct = st["progress_pct"]
        needs_review_count = st["needs_review_count"]
        level_min = int(t.get("level_min", 1))

        if st["is_completed"]:
            state = "needs_review" if needs_review_count >= 2 else "completed"
        elif needs_review_count >= 2 and seen > 0:
            state = "needs_review"
        elif seen > 0:
            state = "in_progress"
        elif level_min <= declared + 1 or t.get("tier", 1) <= 1:
            state = "available"
        else:
            state = "not_started"

        stage_lbl_ru, stage_lbl_en = STAGE_LABELS.get(st["current_stage"], STAGE_LABELS[1])

        result.append(
            {
                **t,
                "state": state,
                "total_materials": total,
                "seen_materials": seen,
                "mastered_materials": mastered,
                "completed_steps": st["completed_steps"],
                "current_stage": st["current_stage"],
                "stage_label_ru": stage_lbl_ru,
                "stage_label_en": stage_lbl_en,
                "progress_pct": progress_pct,
            }
        )
    return result

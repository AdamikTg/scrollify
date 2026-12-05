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
    Personalize educational feed cards:
    - Respects mood easing (tired/angry/bad -> simpler words, familiar reviews, shorter tasks) without changing user's base level.
    - Enforces pedagogy: introduces `word_intro` / `grammar_card` before quizzes referencing `intro_prereq_id`.
    - Prioritizes items with recent mistakes, high hint usage, and weak topics.
    - Reduces frequency of confidently mastered items.
    """
    now = now_utc or utcnow()
    store = get_content_store()
    settings = get_settings()
    all_materials = store.materials(direction)
    if not settings.enable_image_quiz_cards:
        all_materials = [
            m for m in all_materials
            if m.get("format") not in ("image_guess_mcq", "image_guess_input")
        ]
    if topic_id:
        # Include exact topic and any child subtopics
        topics_list = store.topics(direction)
        matching_ids = {topic_id}
        for t in topics_list:
            if t.get("parent_id") == topic_id:
                matching_ids.add(t["id"])
        pool = [m for m in all_materials if m["topic_id"] in matching_ids]
        if not pool:
            pool = all_materials
    else:
        pool = all_materials

    # Load user's progress map for this direction (completely separate for EN vs RU!)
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
    weak_topics = set()
    if latest_diag and isinstance(latest_diag.recommended_topics_json, list):
        for rt in latest_diag.recommended_topics_json:
            if isinstance(rt, dict) and "id" in rt:
                weak_topics.add(rt["id"])

    # Also mark topics with high error rate as weak
    topic_errors: dict[str, int] = {}
    for p in prog_rows:
        if p.wrong_count > p.correct_count:
            topic_errors[p.topic_id] = topic_errors.get(p.topic_id, 0) + (p.wrong_count - p.correct_count)
    for tid, errs in topic_errors.items():
        if errs >= 2:
            weak_topics.add(tid)

    easing_active = mood_today in EASING_MOODS
    effective_level = max(1, base_level - 1) if easing_active else base_level

    seen_ids = {mid for mid, p in prog_map.items() if p.seen_count > 0}
    by_id = {m["id"]: m for m in pool}

    scored: list[tuple[float, dict]] = []
    for m in pool:
        mid = m["id"]
        p = prog_map.get(mid)
        diff = int(m.get("difficulty", 1))
        fmt = m.get("format", "word_intro")
        score = 50.0

        # Distance from user's effective difficulty
        score -= abs(diff - effective_level) * 12.0

        # Mood easing: favor familiar words, gentle intros, shorter formats
        if easing_active:
            if fmt in ("word_intro", "image_guess_mcq", "two_columns"):
                score += 18.0
            if fmt in ("image_guess_input", "sentence_builder"):
                score -= 14.0
            if p and p.correct_count > 0:
                score += 10.0

        # Weak topic boost
        if m["topic_id"] in weak_topics:
            score += 14.0

        # Pedagogical sequencing: introduce new material BEFORE quiz tasks
        prereq = m.get("intro_prereq_id")
        if prereq and prereq in by_id and prereq not in seen_ids:
            score -= 22.0
        if fmt in ("word_intro", "grammar_card") and p is None:
            score += 16.0

        # Adaptive repetition based on real performance
        if p is not None:
            if p.wrong_count > 0 and not p.is_mastered:
                score += 28.0 + min(20.0, p.wrong_count * 6.0)
            if p.hints_used_total >= 2 and not p.is_mastered:
                score += 15.0
            if p.next_review_at:
                nra = p.next_review_at.replace(tzinfo=timezone.utc) if p.next_review_at.tzinfo is None else p.next_review_at
                if nra <= now:
                    score += 22.0
                elif p.is_mastered:
                    score -= 35.0
            elif p.is_mastered:
                score -= 30.0
            elif p.seen_count > 0 and fmt in ("word_intro", "grammar_card"):
                score -= 18.0

        scored.append((score, m))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))

    # Smart format interleaving so users experience ALL task formats right from the first 6 cards
    # (instead of 15 word_intro cards in a row!), while preserving adaptive priority & prerequisites.
    format_rhythm = [
        "word_intro",
        "chat_dialogue",
        "sentence_builder",
        "two_columns",
        "standard_quiz",
        "grammar_card",
        "image_guess_mcq",
        "image_guess_input",
    ]
    buckets: dict[str, list[dict]] = {fmt: [] for fmt in format_rhythm}
    other_bucket: list[dict] = []
    for _, m in scored:
        fmt = m.get("format", "word_intro")
        if fmt in buckets:
            buckets[fmt].append(m)
        else:
            other_bucket.append(m)

    ordered: list[dict] = []
    added: set[str] = set()
    rhythm_idx = 0
    while len(ordered) < limit:
        progressed = False
        for offset in range(len(format_rhythm)):
            fmt = format_rhythm[(rhythm_idx + offset) % len(format_rhythm)]
            q = buckets[fmt]
            while q and q[0]["id"] in added:
                q.pop(0)
            if not q:
                continue
            m = q.pop(0)
            ordered.append(m)
            added.add(m["id"])
            rhythm_idx = (rhythm_idx + offset + 1) % len(format_rhythm)
            progressed = True
            break
        if not progressed:
            while other_bucket and len(ordered) < limit:
                m = other_bucket.pop(0)
                if m["id"] not in added:
                    ordered.append(m)
                    added.add(m["id"])
            break

    # Enrich each card with user-specific state (saved, mastery, easing flag)
    enriched = []
    for m in ordered:
        p = prog_map.get(m["id"])
        enriched.append(
            {
                **m,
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
        if hints_used == 0:
            progress.consecutive_correct += 1
            gain = 50 if progress.consecutive_correct >= 2 else 45
        elif hints_used == 1:
            progress.consecutive_correct += 1
            gain = 30
        else:
            gain = 15
        progress.mastery_score = min(100, progress.mastery_score + gain)
        if progress.mastery_score >= 80 and progress.correct_count >= 2:
            progress.is_mastered = True
            hours = min(168, 24 * (2 ** min(3, progress.consecutive_correct - 1)))
        elif progress.mastery_score >= 75 and hints_used == 0 and progress.wrong_count == 0:
            progress.is_mastered = True
            hours = 36
        else:
            hours = 8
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
        # Aggregate child subtopic materials for tier-0 / tier-1 hubs
        child_ids = [c["id"] for c in topics if c.get("parent_id") == tid]
        t_mats = list(mats_by_topic.get(tid, []))
        for cid in child_ids:
            t_mats.extend(mats_by_topic.get(cid, []))

        total = len(t_mats)
        seen = 0
        mastered = 0
        needs_review_count = 0
        for m in t_mats:
            p = prog_map.get(m["id"])
            if not p:
                continue
            if p.seen_count > 0 or p.attempts_count > 0:
                seen += 1
            if p.is_mastered:
                mastered += 1
            if p.wrong_count > p.correct_count:
                needs_review_count += 1
            elif p.next_review_at:
                nra = p.next_review_at.replace(tzinfo=timezone.utc) if p.next_review_at.tzinfo is None else p.next_review_at
                if nra <= now and p.attempts_count > 0:
                    needs_review_count += 1

        progress_pct = round((mastered / total) * 100) if total > 0 else 0
        level_min = int(t.get("level_min", 1))

        if total > 0 and mastered / total >= 0.75:
            state = "needs_review" if needs_review_count >= 2 else "completed"
        elif needs_review_count >= 2 and seen > 0:
            state = "needs_review"
        elif seen > 0:
            state = "in_progress"
        elif level_min <= declared + 1 or t.get("tier", 1) <= 1:
            state = "available"
        else:
            state = "not_started"

        result.append(
            {
                **t,
                "state": state,
                "total_materials": total,
                "seen_materials": seen,
                "mastered_materials": mastered,
                "progress_pct": progress_pct,
            }
        )
    return result

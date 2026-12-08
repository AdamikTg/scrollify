from __future__ import annotations

import hashlib
import math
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
    1: ("Новые слова и правила", "Words & Grammar"),
    2: ("Узнавание и сопоставление", "Recognition & Matching"),
    3: ("Воспроизведение", "Active Recall"),
    4: ("Сборка предложений", "Sentence Building"),
    5: ("Живая переписка", "Real-Life Dialogue"),
    6: ("Итоговая проверка", "Final Mastery Check"),
}

PHASE_LABELS = {
    0: ("Изучение материала", "Learn & Prime"),
    1: ("Узнавание слов", "Word Recognition"),
    2: ("Сопоставление пар", "Match Pairs"),
    3: ("Воспроизведение", "Active Recall"),
    4: ("Составление фраз", "Sentence Building"),
    5: ("Живая переписка", "Real-Life Dialogue"),
    6: ("Итоговая проверка", "Final Check"),
}

TEACHING_FORMATS = {"word_intro", "grammar_card"}
RECALL_THRESHOLD = 0.72


class TopicLockedError(Exception):
    """Raised when a learner attempts to open a topic whose prerequisites are not yet completed."""

    def __init__(
        self,
        topic_id: str,
        title_ru: str,
        title_en: str,
        missing_prerequisites: list[dict],
        message_ru: str,
        message_en: str,
    ) -> None:
        super().__init__(message_en)
        self.topic_id = topic_id
        self.title_ru = title_ru
        self.title_en = title_en
        self.missing_prerequisites = missing_prerequisites
        self.message_ru = message_ru
        self.message_en = message_en


def get_card_phase(card: dict) -> int:
    """
    Return canonical pedagogical phase (0..6) inside a topic unit:
      0: Teach & Prime (word_intro, grammar_rule, usage_examples)
      1: Recognition (recognition quiz, image_guess_mcq)
      2: Matching (two_columns)
      3: Active Recall (recall quiz, image_guess_input)
      4: Sentence Construction (sentence_builder)
      5: Contextual Dialogue (chat_dialogue)
      6: Final Mastery Check (final_check)
    """
    explicit_phase = card.get("learning_phase")
    if isinstance(explicit_phase, int) and 0 <= explicit_phase <= 6:
        return explicit_phase
    fmt = card.get("format", "word_intro")
    role = card.get("card_role", "")
    if fmt in TEACHING_FORMATS:
        return 0
    if role == "final_check":
        return 6
    if fmt == "chat_dialogue":
        return 5
    if fmt == "sentence_builder":
        return 4
    if fmt == "image_guess_input" or role == "recall":
        return 3
    if fmt == "two_columns":
        return 2
    if fmt == "image_guess_mcq" or role == "recognition":
        return 1
    # Fallback for remaining standard_quiz cards: difficulty >= 2 -> recall (3), else recognition (1)
    return 3 if int(card.get("difficulty", 1)) >= 2 else 1


def get_card_stage(card: dict) -> int:
    """Map pedagogical phase (0..6) onto the 6-step learner progress indicator (1..6)."""
    phase = get_card_phase(card)
    if phase == 0:
        return 1
    if phase in (1, 2):
        return 2
    if phase == 3:
        return 3
    if phase == 4:
        return 4
    if phase == 5:
        return 5
    return 6


def _is_teaching_card(card: dict) -> bool:
    return card.get("format") in TEACHING_FORMATS or get_card_phase(card) == 0


def compute_memory_half_life_hours(progress: MaterialProgress) -> float:
    """
    Continuous Half-Life Regression (HLR)-inspired memory stability estimate (hours).
    No fixed review intervals: scales smoothly with clean completions, streak, errors, and hint reliance.
    """
    exponent = (
        1.8
        + 1.15 * max(0, progress.correct_count)
        + 0.45 * max(0, progress.consecutive_correct)
        - 0.95 * max(0, progress.wrong_count)
        - 0.55 * max(0, progress.hints_used_total)
    )
    exponent = max(-1.5, min(9.5, exponent))
    return float(2.0 ** exponent)


def compute_recall_probability(progress: MaterialProgress | None, now: datetime) -> float:
    """Predict probability of successful independent recall p = 2^(-delta_t / h)."""
    if not progress or progress.attempts_count == 0:
        return 0.0
    last = progress.last_seen_at or now
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    delta_hours = max(0.0, (now - last).total_seconds() / 3600.0)
    half_life = compute_memory_half_life_hours(progress)
    return float(2.0 ** (-delta_hours / max(0.25, half_life)))


def _item_needs_review(progress: MaterialProgress | None, now: datetime) -> bool:
    if not progress or progress.attempts_count == 0:
        return False
    if progress.wrong_count > progress.correct_count:
        return True
    if not progress.is_mastered and (progress.wrong_count > 0 or progress.hints_used_total >= 2):
        return True
    if progress.is_mastered:
        return compute_recall_probability(progress, now) < RECALL_THRESHOLD
    return False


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
    graded_mastery_sum = 0.0
    final_check_total = 0
    final_check_passed = 0
    unresolved_errors = 0
    needs_review_count = 0
    active_phase = 6

    for m in topic_cards:
        p = prog_map.get(m["id"])
        is_teach = _is_teaching_card(m)
        phase = get_card_phase(m)
        is_final = phase == 6

        if is_teach:
            teaching_total += 1
        else:
            graded_total += 1
            if is_final:
                final_check_total += 1

        card_done = False
        if p:
            if p.seen_count > 0 or p.attempts_count > 0:
                seen += 1
            if is_teach:
                if p.seen_count > 0:
                    teaching_done += 1
                    card_done = True
            else:
                graded_mastery_sum += max(0, min(100, p.mastery_score))
                if p.is_mastered:
                    graded_mastered += 1
                    if is_final:
                        final_check_passed += 1
                    card_done = True
                if not p.is_mastered and p.wrong_count > p.correct_count:
                    unresolved_errors += 1
                if _item_needs_review(p, now):
                    needs_review_count += 1
        if not card_done and phase < active_phase:
            active_phase = phase

    # Viewing teaching cards alone caps progress at 25%; real 25%->100% progress requires practice mastery!
    teach_ratio = (teaching_done / teaching_total) if teaching_total > 0 else 1.0
    if graded_total > 0:
        practice_ratio = (graded_mastery_sum / (graded_total * 100.0))
        progress_pct = round(teach_ratio * 25.0 + practice_ratio * 75.0)
    else:
        progress_pct = round(teach_ratio * 100.0) if total > 0 else 0

    mastered_ratio = (graded_mastered / graded_total) if graded_total > 0 else 0.0
    final_ok = (final_check_passed >= final_check_total) if final_check_total > 0 else True
    teach_ok = (teaching_done >= teaching_total) if teaching_total > 0 else True

    # Real completion: taught material studied (or all practice mastered) + >=75% independent mastery
    # + Final Check passed + zero unresolved mistakes!
    is_completed = (
        graded_total > 0
        and mastered_ratio >= 0.75
        and final_ok
        and unresolved_errors == 0
        and (teach_ok or mastered_ratio >= 0.99)
    )
    if is_completed:
        progress_pct = max(progress_pct, 92)
        if graded_mastered == graded_total and teach_ok:
            progress_pct = 100

    completed_steps = teaching_done + graded_mastered
    current_stage = 6 if is_completed else get_card_stage({"learning_phase": active_phase})

    return {
        "total": total,
        "seen": seen,
        "teaching_total": teaching_total,
        "teaching_done": teaching_done,
        "graded_total": graded_total,
        "graded_mastered": graded_mastered,
        "final_check_total": final_check_total,
        "final_check_passed": final_check_passed,
        "unresolved_errors": unresolved_errors,
        "completed_steps": completed_steps,
        "needs_review_count": needs_review_count,
        "progress_pct": min(100, max(0, progress_pct)),
        "is_completed": is_completed,
        "current_phase": 6 if is_completed else active_phase,
        "current_stage": current_stage,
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
    Enforce strict taught-before-tested progression inside a topic:
      Phase 0: Teach & Prime (word_intro -> grammar_rule -> usage_examples)
      Phase 1: Recognition
      Phase 2: Matching (two_columns)
      Phase 3: Active Recall
      Phase 4: Sentence Construction (sentence_builder)
      Phase 5: Contextual Dialogue (chat_dialogue)
      Phase 6: Final Mastery Check (final_check)

    Struggling items (wrong_count >= 1 unmastered or heavy hints >= 2) automatically resurface
    with their prerequisite teaching explanation BEFORE Phase 6 Final Check.
    """
    by_id = {m["id"]: m for m in topic_cards}
    unseen_teach: list[dict] = []
    seen_teach: list[dict] = []
    phase_buckets: dict[int, list[dict]] = {1: [], 2: [], 3: [], 4: [], 5: [], 6: []}
    mastered_tail: list[dict] = []

    def teach_suborder(card: dict) -> int:
        if card.get("format") == "word_intro":
            return 0
        if card.get("card_role") == "grammar_rule":
            return 1
        if card.get("card_role") == "usage_examples":
            return 2
        return 1

    for m in topic_cards:
        phase = get_card_phase(m)
        p = prog_map.get(m["id"])
        if _is_teaching_card(m):
            if p and p.seen_count > 0:
                seen_teach.append(m)
            else:
                unseen_teach.append(m)
        else:
            if p and p.is_mastered and not _item_needs_review(p, now):
                mastered_tail.append(m)
            else:
                phase_buckets[phase].append(m)

    # Strict Phase 0 order: new words -> grammar rule -> usage examples
    unseen_teach.sort(key=lambda m: (teach_suborder(m), int(m.get("difficulty", 1)), m["id"]))

    def practice_sort_key(m: dict) -> tuple:
        p = prog_map.get(m["id"])
        # Weakest recall & highest mistakes surface first inside their phase
        needs_rev = 0 if _item_needs_review(p, now) else 1
        wrong_boost = -(p.wrong_count if (p and not p.is_mastered) else 0)
        hint_boost = -(p.hints_used_total if (p and not p.is_mastered) else 0)
        diff_dist = abs(int(m.get("difficulty", 1)) - effective_level)
        fmt = m.get("format", "")
        easing_pen = 1 if (easing_active and fmt in ("image_guess_input", "sentence_builder")) else 0
        return (needs_rev, wrong_boost, hint_boost, easing_pen, diff_dist, m["id"])

    for ph in phase_buckets:
        phase_buckets[ph].sort(key=practice_sort_key)

    ordered: list[dict] = []
    added: set[str] = set()

    def push(card: dict) -> None:
        if card["id"] not in added:
            ordered.append(card)
            added.add(card["id"])

    # Phase 0: Unseen teaching cards strictly first (Taught-Before-Tested!)
    for m in unseen_teach:
        push(m)

    # Find teaching refreshers for remediation when learner struggles
    grammar_ref = next(
        (m for m in seen_teach if m.get("format") == "grammar_card" and m.get("card_role") != "usage_examples"),
        None,
    )
    first_word_ref = next((m for m in seen_teach if m.get("format") == "word_intro"), None)

    # Phases 1 -> 5: Recognition -> Matching -> Recall -> Sentence Construction -> Dialogue
    for ph in (1, 2, 3, 4, 5):
        for m in phase_buckets[ph]:
            p = prog_map.get(m["id"])
            struggling = bool(
                p and not p.is_mastered and (p.wrong_count >= 1 or p.hints_used_total >= 2)
            )
            if struggling:
                prereq_id = m.get("intro_prereq_id")
                if prereq_id and prereq_id in by_id:
                    push(by_id[prereq_id])
                elif m.get("skill") == "grammar" and grammar_ref:
                    push(grammar_ref)
                elif first_word_ref:
                    push(first_word_ref)
                elif grammar_ref:
                    push(grammar_ref)
            push(m)

    # Phase 6: Final Mastery Check always closes the topic after remediation & practice
    for m in phase_buckets[6]:
        p = prog_map.get(m["id"])
        if p and not p.is_mastered and p.wrong_count >= 1 and grammar_ref:
            push(grammar_ref)
        push(m)

    if include_completed_tail:
        seen_teach.sort(key=lambda m: (teach_suborder(m), m["id"]))
        mastered_tail.sort(key=lambda m: (get_card_phase(m), m["id"]))
        for m in seen_teach:
            push(m)
        for m in mastered_tail:
            push(m)

    return ordered


def _topic_credited_by_diagnostic(topic: dict, diag: DiagnosticResult | None) -> bool:
    """
    Determine if a strong placement diagnostic credits a foundational topic so advanced learners
    start at their real learning frontier instead of grinding A1 basics.
    """
    if not diag or topic.get("tier", 1) == 0:
        return False
    est = int(diag.estimated_level or 1)
    lvl_min = int(topic.get("level_min", 1))
    if est < 2 or lvl_min >= est:
        return False

    skills = diag.skills_json if isinstance(diag.skills_json, dict) else {}
    vals = [float(v) for v in skills.values() if isinstance(v, (int, float))]
    avg_skill = (sum(vals) / len(vals)) if vals else 0.0

    # Require genuine demonstrated competency on the diagnostic (not lucky 1/10 guessing!)
    if lvl_min == 1 and est >= 2:
        # Credit entry foundations (prereqs empty) for A2+ learners with >=60% overall skill,
        # and all level_min=1 topics for B1+ (est >= 3) learners with >=65% skill.
        if est >= 3 and avg_skill >= 65:
            return True
        if not topic.get("prerequisites") and avg_skill >= 60:
            return True
    if lvl_min == 2 and est >= 3 and avg_skill >= 72:
        return True
    return False


def build_word_intro_choices(material: dict, all_materials: list[dict]) -> tuple[list[str], int]:
    """Build deterministic 4-button translation choices for any word_intro card."""
    correct_tr = str(material.get("translation") or "").strip()
    if not correct_tr:
        return [], 0
    pool: list[str] = []
    seen = {correct_tr.lower()}
    # Prefer distractors from same or adjacent topics, then all word_intro cards
    for cand in all_materials:
        if cand.get("format") != "word_intro":
            continue
        tr = str(cand.get("translation") or "").strip()
        if tr and tr.lower() not in seen:
            seen.add(tr.lower())
            pool.append(tr)
    seed_bytes = hashlib.md5(str(material.get("id", "")).encode("utf-8")).digest()
    start = int.from_bytes(seed_bytes[:2], "big") % max(1, len(pool))
    distractors = [pool[(start + i * 3) % len(pool)] for i in range(min(3, len(pool)))]
    # Deduplicate just in case pool is tiny
    uniq_dist: list[str] = []
    for d in distractors:
        if d.lower() != correct_tr.lower() and d not in uniq_dist:
            uniq_dist.append(d)
    for d in pool:
        if len(uniq_dist) >= 3:
            break
        if d.lower() != correct_tr.lower() and d not in uniq_dist:
            uniq_dist.append(d)

    opts = list(uniq_dist[:3])
    pos = seed_bytes[2] % (len(opts) + 1)
    opts.insert(pos, correct_tr)
    return opts, pos


def build_grammar_sandbox_items(material: dict) -> list[dict]:
    """Turn static grammar_card examples into interactive clickable sandbox chips (no static tables!)."""
    examples = material.get("examples") or []
    items: list[dict] = []
    for idx, ex in enumerate(examples[:4]):
        target = str(ex.get("target") or "").strip()
        trans = str(ex.get("translation") or "").strip()
        if not target:
            continue
        # Use concise opening phrase / first 2 words as chip label
        words = target.split()
        chip = " ".join(words[:2]).rstrip(",.!?;:") if len(words) >= 2 else target
        items.append(
            {
                "id": f"sb_{idx}",
                "chip_label": chip,
                "example_en": target,
                "example_ru": trans,
                "tts_text": target,
            }
        )
    return items


def build_card_peek_info(material: dict) -> dict | None:
    """Provide on-demand tap-to-peek meaning & audio info for Feed cards."""
    fmt = material.get("format")
    if fmt == "word_intro":
        return {
            "word": material.get("target_text", ""),
            "ipa": material.get("transcription", ""),
            "translation": material.get("translation", ""),
            "example": material.get("example_target", ""),
            "example_ru": material.get("example_translation", ""),
            "tts_text": material.get("tts_text") or material.get("target_text", ""),
        }
    if material.get("hints"):
        return {
            "word": material.get("prompt_title") or material.get("question") or "",
            "ipa": "",
            "translation": material["hints"][0],
            "example": material["hints"][1] if len(material["hints"]) > 1 else "",
            "example_ru": "",
            "tts_text": material.get("tts_text", ""),
        }
    return None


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
    Build a unified, mastery-gated vertical educational feed synchronized with Materials:
    - Rejects direct requests to server-locked topics with TopicLockedError (HTTP 403).
    - Main feed strictly prioritizes unlocked topics (in_progress -> needs_review ->
      diagnostic frontier available -> unlocked available) and walks Phase 0 -> 6 inside each topic.
    - Respects mood easing and injects teaching refreshers on repeated mistakes or heavy hint reliance.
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

    # Single source of truth for topic states, locks & diagnostic placement
    map_nodes = await compute_topic_map_states(db, user, direction, now_utc=now)
    node_by_id = {n["id"]: n for n in map_nodes}

    # Server-side enforcement: locked topics cannot be opened directly!
    if topic_id and topic_id in node_by_id:
        target_node = node_by_id[topic_id]
        if target_node.get("is_locked"):
            raise TopicLockedError(
                topic_id=topic_id,
                title_ru=target_node.get("title_ru", topic_id),
                title_en=target_node.get("title_en", topic_id),
                missing_prerequisites=target_node.get("missing_prerequisites") or [],
                message_ru=target_node.get("unlock_requirement_ru") or "Сначала пройди предыдущую тему.",
                message_en=target_node.get("unlock_requirement_en") or "Complete the prerequisite topic first.",
            )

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

    # Compute learner's live accuracy to dynamically adapt frontier difficulty
    graded_attempts = sum(p.attempts_count for p in prog_rows if p.attempts_count > 0)
    graded_correct = sum(p.correct_count for p in prog_rows if p.attempts_count > 0)
    live_accuracy = (graded_correct / graded_attempts) if graded_attempts >= 4 else 0.78

    easing_active = mood_today in EASING_MOODS
    if easing_active or live_accuracy < 0.62:
        effective_level = max(1, base_level - 1)
    elif live_accuracy >= 0.88 and graded_attempts >= 6:
        effective_level = min(4, base_level + 1)
    else:
        effective_level = base_level

    mats_by_topic: dict[str, list[dict]] = {}
    for m in all_materials:
        mats_by_topic.setdefault(m["topic_id"], []).append(m)

    if topic_id:
        ordered_topic_ids = [topic_id] if mats_by_topic.get(topic_id) else []
        if not ordered_topic_ids:
            ordered_topic_ids = [
                n["id"]
                for n in map_nodes
                if n.get("tier", 1) > 0 and not n.get("is_locked") and mats_by_topic.get(n["id"])
            ]
    else:
        unlocked_nodes = [
            n
            for n in map_nodes
            if n.get("tier", 1) > 0 and not n.get("is_locked") and mats_by_topic.get(n["id"])
        ]

        def topic_priority_key(idx_n: tuple[int, dict]) -> tuple:
            idx, n = idx_n
            tid = n["id"]
            st = n["state"]
            lvl_min = int(n.get("level_min", 1))
            is_weak = tid in weak_topics

            if st == "in_progress":
                band = 0
            elif st == "needs_review":
                band = 1
            elif st == "available" and is_weak:
                band = 2
            elif st == "available":
                band = 3
            else:
                band = 4  # completed topics only as review tail once active frontier is exhausted
            return (band, abs(lvl_min - effective_level), lvl_min, n.get("tier", 1), idx)

        ordered_topic_ids = [
            n["id"] for _, n in sorted(enumerate(unlocked_nodes), key=topic_priority_key)
        ]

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
            # Main Feed ("Лента") is strictly interactive practice & progression;
            # structured teaching lives in Lessons ("Уроки") and topic-scoped study.
            practice_cards = [c for c in t_cards if not _is_teaching_card(c)]
            if not practice_cards:
                continue
            node = node_by_id.get(tid, {})
            # Skip already-completed topics during primary pass (keep them in deferred review tail)
            if node.get("state") == "completed":
                full_seq = _order_topic_cards_pedagogically(
                    practice_cards, prog_map, effective_level, easing_active, now, include_completed_tail=True
                )
                for m in full_seq:
                    deferred_review.append(m)
                continue

            active_seq = _order_topic_cards_pedagogically(
                practice_cards, prog_map, effective_level, easing_active, now, include_completed_tail=False
            )
            full_seq = _order_topic_cards_pedagogically(
                practice_cards, prog_map, effective_level, easing_active, now, include_completed_tail=True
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

    # Infinite practice progression for Main Feed ("Лента"): if unlocked topics alone have fewer
    # practice cards than `limit`, extend smoothly with level-appropriate practice exercises.
    if not topic_id and len(ordered) < limit:
        extra_practice = [
            m
            for m in all_materials
            if m["id"] not in added_ids and not _is_teaching_card(m)
        ]
        extra_practice.sort(
            key=lambda m: (
                abs(int(m.get("difficulty", 1)) - effective_level),
                int(m.get("difficulty", 1)),
                get_card_phase(m),
                m["id"],
            )
        )
        for m in extra_practice:
            ordered.append(m)
            added_ids.add(m["id"])
            if len(ordered) >= limit:
                break

    ordered = ordered[:limit]

    all_store_materials = store.materials(direction)
    enriched = []
    for m in ordered:
        tid = m["topic_id"]
        node = node_by_id.get(tid, {})
        p = prog_map.get(m["id"])
        phase = get_card_phase(m)
        stage = get_card_stage(m)
        lbl_ru, lbl_en = PHASE_LABELS.get(phase, STAGE_LABELS[1])
        tmeta = topic_meta.get(tid, {})
        extra: dict = {}
        if m.get("format") == "word_intro":
            c_opts, _ = build_word_intro_choices(m, all_store_materials)
            if len(c_opts) >= 2:
                extra["choice_options"] = c_opts
        elif m.get("format") == "grammar_card":
            extra["sandbox_items"] = build_grammar_sandbox_items(m)
        peek = build_card_peek_info(m)
        if peek:
            extra["peek_info"] = peek

        enriched.append(
            {
                **m,
                **extra,
                "learning_phase": phase,
                "learning_stage": stage,
                "stage_label_ru": lbl_ru,
                "stage_label_en": lbl_en,
                "topic_title_ru": tmeta.get("title_ru", ""),
                "topic_title_en": tmeta.get("title_en", ""),
                "topic_state": node.get("state", "available"),
                "topic_progress_pct": node.get("progress_pct", 0),
                "is_saved": m["id"] in saved_ids,
                "attempts_count": p.attempts_count if p else 0,
                "mastery_score": p.mastery_score if p else 0,
                "is_mastered": p.is_mastered if p else False,
                "seen_count": p.seen_count if p else 0,
                "recall_probability": round(compute_recall_probability(p, now), 3) if p else 0.0,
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
    Update real competency and continuous memory stability (no hardcoded fixed review intervals):
    - Passive viewing NEVER sets is_mastered=True.
    - Weighs correctness, hint independence (0 vs 1 vs 2-3 hints), streak, and past mistakes.
    - Next review horizon derives continuously from individualized HLR memory half-life.
    """
    now = now_utc or utcnow()
    progress.attempts_count += 1
    progress.hints_used_total += max(0, hints_used)
    progress.last_seen_at = now

    if is_correct:
        progress.correct_count += 1
        if hints_used == 0 and progress.wrong_count == 0:
            progress.consecutive_correct += 1
            gain = 82
        elif hints_used == 0:
            progress.consecutive_correct += 1
            # After an earlier mistake, require 2 clean consecutive confirmations for full mastery
            gain = 55 if progress.consecutive_correct >= 2 else 45
        elif hints_used == 1:
            progress.consecutive_correct += 1
            gain = 40
        else:
            # Heavy hint usage (2-3 hints): scaffolded credit only, must prove independence later
            progress.consecutive_correct = 0
            gain = 18

        progress.mastery_score = min(100, progress.mastery_score + gain)
        independent_win = (
            (hints_used == 0 and progress.wrong_count == 0)
            or (hints_used == 0 and progress.consecutive_correct >= 2)
            or (hints_used <= 1 and progress.correct_count >= 2 and progress.wrong_count == 0)
        )
        if progress.mastery_score >= 80 and independent_win:
            progress.is_mastered = True
    else:
        progress.wrong_count += 1
        progress.consecutive_correct = 0
        progress.mastery_score = max(0, progress.mastery_score - 30)
        progress.is_mastered = False

    # Dynamic HLR-derived review horizon: time until predicted recall drops to RECALL_THRESHOLD (0.72)
    half_life_h = compute_memory_half_life_hours(progress)
    threshold_factor = -math.log2(RECALL_THRESHOLD)  # ~0.4739
    dynamic_hours = half_life_h * threshold_factor
    progress.next_review_at = now + timedelta(hours=dynamic_hours)


async def compute_topic_map_states(
    db: AsyncSession,
    user: User,
    direction: str,
    now_utc: datetime | None = None,
) -> list[dict]:
    """
    Server-authoritative computation of the 5 visual & educational states in Materials:
      - locked       ("Заблокированная" — prerequisites not met; cannot open)
      - available    ("Доступная" — prerequisites met; ready to study)
      - in_progress  ("Текущая" — actively being studied with live mastery %)
      - completed    ("Пройденная" — real independent mastery + Final Check passed, or diagnostic credit)
      - needs_review ("Требует повторения" — unresolved mistakes or decayed predicted recall)
    """
    now = now_utc or utcnow()
    store = get_content_store()
    topics = store.topics(direction)
    materials = store.materials(direction)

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

    latest_diag = await db.scalar(
        select(DiagnosticResult)
        .where(
            DiagnosticResult.user_id == user.id,
            DiagnosticResult.direction == direction,
        )
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )

    topic_by_id = {t["id"]: t for t in topics}
    raw_stats: dict[str, dict] = {}
    diag_credited: dict[str, bool] = {}

    for t in topics:
        tid = t["id"]
        t_mats = list(materials) if t.get("tier", 1) == 0 else list(mats_by_topic.get(tid, []))
        raw_stats[tid] = _compute_topic_stats(t_mats, prog_map, now)
        diag_credited[tid] = _topic_credited_by_diagnostic(t, latest_diag)

    # First pass: determine which topics count as satisfied prerequisites
    satisfied_ids: set[str] = set()
    for t in topics:
        tid = t["id"]
        if t.get("tier", 1) == 0:
            satisfied_ids.add(tid)
            continue
        if raw_stats[tid]["is_completed"] or diag_credited[tid]:
            satisfied_ids.add(tid)

    # Second pass: compute final state, lock metadata, and unlock requirements
    result = []
    completed_topics_count = 0
    curriculum_topics_count = sum(1 for t in topics if t.get("tier", 1) > 0)

    for t in topics:
        tid = t["id"]
        st = raw_stats[tid]
        prereqs = [pid for pid in (t.get("prerequisites") or []) if pid in topic_by_id]
        missing = [
            {
                "id": pid,
                "title_ru": topic_by_id[pid].get("title_ru", pid),
                "title_en": topic_by_id[pid].get("title_en", pid),
            }
            for pid in prereqs
            if pid not in satisfied_ids
        ]
        credited = diag_credited[tid]
        is_mastered_topic = st["is_completed"] or credited
        is_locked = False
        unlock_ru = ""
        unlock_en = ""

        if t.get("tier", 1) == 0:
            state = "completed" if st["is_completed"] else ("in_progress" if st["seen"] > 0 else "available")
        elif is_mastered_topic:
            if st["needs_review_count"] >= 1 and st["seen"] > 0:
                state = "needs_review"
            else:
                state = "completed"
            completed_topics_count += 1
        elif missing:
            state = "locked"
            is_locked = True
            names_ru = " и ".join(f"«{m['title_ru']}»" for m in missing)
            names_en = " and ".join(f'"{m["title_en"]}"' for m in missing)
            unlock_ru = f"Чтобы открыть тему «{t.get('title_ru', tid)}», сначала пройди {names_ru}."
            unlock_en = f'Complete {names_en} first to unlock "{t.get("title_en", tid)}".'
        elif st["needs_review_count"] >= 2 and st["seen"] > 0:
            state = "needs_review"
        elif st["seen"] > 0:
            state = "in_progress"
        else:
            state = "available"

        progress_pct = 100 if (credited and st["progress_pct"] < 100 and state == "completed") else st["progress_pct"]
        phase_lbl_ru, phase_lbl_en = PHASE_LABELS.get(st["current_phase"], STAGE_LABELS[1])

        result.append(
            {
                **t,
                "state": state,
                "is_locked": is_locked,
                "unlocked_by_diagnostic": credited,
                "missing_prerequisites": missing,
                "unlock_requirement_ru": unlock_ru,
                "unlock_requirement_en": unlock_en,
                "total_materials": st["total"],
                "seen_materials": st["seen"],
                "mastered_materials": st["graded_mastered"],
                "graded_total": st["graded_total"],
                "final_check_passed": st["final_check_passed"] >= st["final_check_total"] if st["final_check_total"] > 0 else True,
                "completed_steps": st["completed_steps"],
                "current_phase": st["current_phase"],
                "current_stage": st["current_stage"],
                "stage_label_ru": phase_lbl_ru,
                "stage_label_en": phase_lbl_en,
                "progress_pct": progress_pct,
            }
        )

    # Update Tier-0 hub overall % to reflect real completed/mastered curriculum progress
    if result and result[0].get("tier") == 0 and curriculum_topics_count > 0:
        avg_pct = round(
            sum(n["progress_pct"] for n in result if n.get("tier", 1) > 0) / curriculum_topics_count
        )
        result[0]["progress_pct"] = avg_pct
        if completed_topics_count > 0 and result[0]["state"] == "available":
            result[0]["state"] = "in_progress"

    return result

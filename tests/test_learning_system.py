"""End-to-end tests for Scrollify's 7-Stage Mandatory Sequential Learning System:
- Sequential Sections -> Topics -> Lessons with strict server-side prerequisite locks (403)
- Forward step skip blocked in BOTH Lesson Player (403) AND Feed (/api/feed/swipe step_locked),
  while backward review remains completely free
- 7-Stage flow:
    Stage 1: vocab_intro
    Stage 2: grammar_intro
    Stage 3: context_demo (with "why" explanations)
    Stage 4: primary practice (2x2 image_choice, translate_en_ru, match_pairs)
    Stage 5: application (sentence_builder, self-typed type_word, listening_choice, chat_dialogue)
    Stage 6: checkpoint (>=70% pass, zero pre-hints)
    Stage 7: results & unlock
- Multi-context mastery: word is NEVER marked mastered after 1 single correct answer
- Mistake remediation: returns review_material + appends error-retry step in a new format
- Section Diagnostic Skill Confirmation (Jump Here >=80% pass unlocks section)
"""
from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from backend.app.config import Settings, get_settings
from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.services.content_loader import get_content_store


@pytest_asyncio.fixture
async def learn_client():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    app = create_app()

    async def _override_db():
        async with session_factory() as s:
            yield s

    dev_settings = Settings(dev_mode=True, allow_test_stars_purchase=True, bot_token="")
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_settings] = lambda: dev_settings

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    await engine.dispose()


def _headers(uid: int) -> dict[str, str]:
    return {"X-Dev-User-Id": str(uid), "X-Timezone-Offset": "180"}


def _expected_answer_for_step(curr: dict, topic_id: str, lesson_id: str, step_client: dict):
    step_id = step_client["id"]
    stype = step_client["type"]
    if stype in ("vocab_intro", "grammar_intro", "context_demo"):
        return {"acknowledged": True}

    # Look up in static curriculum first
    for sec in curr["sections"]:
        for tp in sec["topics"]:
            if tp["id"] != topic_id:
                continue
            for les in tp["lessons"]:
                if les["id"] != lesson_id:
                    continue
                for st in les["steps"]:
                    if st["id"] == step_id:
                        if st["type"] == "match_pairs":
                            return {p["key"]: p["right"] for p in st["pairs"]}
                        if st["type"] == "sentence_builder":
                            return st["tokens"]
                        return st["expected"]

    # Dynamically appended adaptive / error-retry / hard exercise lookup by word_key across topic words
    wkey = step_client.get("word_key")
    for sec in curr["sections"]:
        for tp in sec["topics"]:
            for w in tp.get("words", []):
                if w["key"] == wkey:
                    if stype in ("type_word", "translate_ru_en"):
                        return w["word"]
                    if stype == "translate_en_ru":
                        return w["translation"]
    return "hello"


@pytest.mark.asyncio
async def test_locked_topics_lessons_and_forward_step_skip_blocked(learn_client: AsyncClient):
    h = _headers(601001)
    r = await learn_client.get("/api/learn/path", headers=h)
    assert r.status_code == 200
    data = r.json()
    assert len(data["sections"]) == 5
    sec1 = data["sections"][0]
    assert "guidebook" in sec1 and len(sec1["guidebook"]["words"]) > 0
    t1, t2 = sec1["topics"][0], sec1["topics"][1]
    assert t1["id"] == "greetings" and t1["state"] == "current"
    assert t2["id"] == "pronouns_to_be" and t2["state"] == "locked"

    # Attempting to open locked topic or locked lesson MUST return 403!
    assert (await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/pronouns_to_be/pronouns_to_be_l1_words/start", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/start", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/start", headers=h)).status_code == 403

    # Start Lesson 1 (current_step_index == 0) and try to jump forward to step_index == 3 -> MUST return 403!
    st1 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/start", headers=h)).json()
    assert st1["current_step_index"] == 0
    skip_attempt = await learn_client.post(
        "/api/learn/lessons/greetings/greetings_l1_words/step",
        headers=h,
        json={"step_index": 3, "answer": "привет"},
    )
    assert skip_attempt.status_code == 403

    # Complete step 0 (word_discover) -> now step 1 is unlocked, AND backward review of step 0 remains allowed (200)!
    curr = get_content_store().curriculum("ru_en")
    ans0 = _expected_answer_for_step(curr, "greetings", "greetings_l1_words", st1["steps"][0])
    ok0 = await learn_client.post(
        "/api/learn/lessons/greetings/greetings_l1_words/step",
        headers=h,
        json={"step_index": 0, "answer": ans0},
    )
    assert ok0.status_code == 200 and ok0.json()["is_correct"] is True
    back0 = await learn_client.post(
        "/api/learn/lessons/greetings/greetings_l1_words/step",
        headers=h,
        json={"step_index": 0, "answer": ans0},
    )
    assert back0.status_code == 200


@pytest.mark.asyncio
async def test_feed_free_swiping_forward_and_backward_even_when_unsolved(learn_client: AsyncClient):
    h = _headers(601002)
    feed = (await learn_client.get("/api/feed?limit=12", headers=h)).json()
    cards = feed["cards"]
    assert len(cards) >= 3
    c0, c1, c2 = cards[0], cards[1], cards[2]

    # Forward swipe past unsolved/unstudied cards MUST be freely allowed in Feed!
    forward_free = (
        await learn_client.post(
            "/api/feed/swipe",
            headers=h,
            json={
                "from_material_id": c0["id"],
                "to_material_id": c1["id"],
                "position_index": 1,
                "direction_delta": 1,
            },
        )
    ).json()
    assert forward_free["allowed"] is True
    assert not forward_free.get("step_locked")

    forward_2 = (
        await learn_client.post(
            "/api/feed/swipe",
            headers=h,
            json={
                "from_material_id": c1["id"],
                "to_material_id": c2["id"],
                "position_index": 2,
                "direction_delta": 1,
            },
        )
    ).json()
    assert forward_2["allowed"] is True

    # Backward swipe also remains completely free!
    backward = (
        await learn_client.post(
            "/api/feed/swipe",
            headers=h,
            json={
                "from_material_id": c2["id"],
                "to_material_id": c1["id"],
                "position_index": 1,
                "direction_delta": -1,
            },
        )
    ).json()
    assert backward["allowed"] is True


@pytest.mark.asyncio
async def test_full_7_stage_cycle_multi_context_mastery_remediation_and_unlock(learn_client: AsyncClient):
    h = _headers(601003)
    curr = get_content_store().curriculum("ru_en")

    # 1. Start Lesson 1 (gradual 1-word-at-a-time word_discover + 2x2 image_choice & primary practice)
    st1 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/start", headers=h)).json()
    step_types_l1 = [s["type"] for s in st1["steps"]]
    assert "word_discover" in step_types_l1
    assert "image_choice" in step_types_l1
    for s in st1["steps"]:
        if s["type"] not in ("vocab_intro", "grammar_intro", "context_demo"):
            assert "expected" not in s, "Expected answer leaked to client!"

    steps_l1 = list(st1["steps"])
    # Complete gradual word_discover steps 0 & 1 -> verify single-answer multi-context rule & mid-lesson resume!
    for idx in (0, 1):
        ans_i = _expected_answer_for_step(curr, "greetings", "greetings_l1_words", steps_l1[idx])
        res = await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": idx, "answer": ans_i, "hints_used": 0, "response_time_ms": 1800},
        )
        assert res.status_code == 200 and res.json()["is_correct"] is True

    # After 1 correct answer per word in a single context, neither word may be marked mastered yet!
    path_mid = (await learn_client.get("/api/learn/path", headers=h)).json()
    assert path_mid["adaptive_summary"]["mastered_words"] == 0, "Word marked mastered after just 1 answer!"

    resumed = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/start", headers=h)).json()
    assert resumed["current_step_index"] == 2

    # Answer step 2 (2x2 image_choice) CORRECTLY in a 2nd context -> word mastery progresses!
    ans2 = _expected_answer_for_step(curr, "greetings", "greetings_l1_words", steps_l1[2])
    r2 = await learn_client.post(
        "/api/learn/lessons/greetings/greetings_l1_words/step",
        headers=h,
        json={"step_index": 2, "answer": ans2, "hints_used": 0, "response_time_ms": 1800},
    )
    assert r2.status_code == 200 and r2.json()["is_correct"] is True

    # Test 3-STEP PROGRESSIVE INTERACTIVE SCAFFOLDING on step 3 (NEVER spoil answer on attempts 1 & 2!):
    # Attempt 1 -> Stage 1 Nudge (Намёк), expected stays empty, retry allowed!
    sc1 = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": 3, "answer": "заведомо неверный ответ", "attempt_num": 1},
        )
    ).json()
    assert sc1["is_correct"] is False
    assert sc1["retry_allowed"] is True
    assert sc1["scaffold_stage"] == 1
    assert sc1["expected"] == ""
    assert sc1["nudge"]

    # Attempt 2 -> Stage 2 Hint (50/50 elimination), expected still empty, retry allowed!
    sc2 = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": 3, "answer": "второй неверный ответ", "attempt_num": 2},
        )
    ).json()
    assert sc2["is_correct"] is False
    assert sc2["retry_allowed"] is True
    assert sc2["scaffold_stage"] == 2
    assert sc2["expected"] == ""
    assert sc2["clue"]
    assert sc2["extra_eliminated_option"]

    # Attempt 3 -> Stage 3 Interactive Breakdown + review_material + appended error-retry step!
    wrong_res = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": 3, "answer": "третий неверный ответ", "attempt_num": 3},
        )
    ).json()
    assert wrong_res["is_correct"] is False
    assert wrong_res["scaffold_stage"] == 3
    assert wrong_res["interactive_breakdown"] is not None
    assert wrong_res["interactive_breakdown"]["left"] and wrong_res["interactive_breakdown"]["right"]
    assert wrong_res["review_material"] is not None
    assert wrong_res["appended_step"] is not None
    assert wrong_res["appended_step"]["is_error_retry"] is True
    steps_l1.append(wrong_res["appended_step"])

    # Finish remaining steps of Lesson 1 (including the appended remediation step!)
    idx = 4
    while idx < len(steps_l1):
        ans = _expected_answer_for_step(curr, "greetings", "greetings_l1_words", steps_l1[idx])
        sr = (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l1_words/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).json()
        if sr.get("appended_step"):
            steps_l1.append(sr["appended_step"])
        idx += 1

    comp1 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/complete", headers=h)).json()
    assert comp1["passed"] is True
    assert comp1["oranges_awarded"] > 0

    # 2. Lesson 2 — verify interactive Stage 2 (grammar_intro sandbox + mini_check) AND Stage 3 (context_demo + interactive_pick!)
    st2 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/start", headers=h)).json()
    step_types_l2 = [s["type"] for s in st2["steps"]]
    assert "grammar_intro" in step_types_l2
    assert "context_demo" in step_types_l2
    gram_step = next(s for s in st2["steps"] if s["type"] == "grammar_intro")
    assert len(gram_step.get("sandbox_chips", [])) >= 2
    assert gram_step.get("mini_check") and len(gram_step["mini_check"].get("options", [])) >= 2
    demo_step = next(s for s in st2["steps"] if s["type"] == "context_demo")
    assert len(demo_step["situations"]) >= 2 and demo_step["situations"][0].get("why")
    assert demo_step.get("interactive_pick") and len(demo_step["interactive_pick"].get("options", [])) >= 2

    steps_l2 = list(st2["steps"])
    idx = 0
    while idx < len(steps_l2):
        ans = _expected_answer_for_step(curr, "greetings", "greetings_l2_grammar", steps_l2[idx])
        sr = (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l2_grammar/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).json()
        if sr.get("appended_step"):
            steps_l2.append(sr["appended_step"])
        idx += 1
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/complete", headers=h)).json()["passed"] is True

    # 3. Lesson 3 — verify gradual discovery of words 5-6 + sentence_builder + adaptive mistake review!
    st3 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l3_practice/start", headers=h)).json()
    step_types_l3 = [s["type"] for s in st3["steps"]]
    assert "word_discover" in step_types_l3
    assert "sentence_builder" in step_types_l3
    assert any(s.get("is_adaptive_review") for s in st3["steps"])

    steps_l3 = list(st3["steps"])
    idx = 0
    while idx < len(steps_l3):
        ans = _expected_answer_for_step(curr, "greetings", "greetings_l3_practice", steps_l3[idx])
        sr = (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l3_practice/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).json()
        if sr.get("appended_step"):
            steps_l3.append(sr["appended_step"])
        idx += 1
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l3_practice/complete", headers=h)).json()["passed"] is True

    # 4. Lesson 4 (Stage 5 active production: listening_choice + self-typed type_word + chat_dialogue)
    st4 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l4_context/start", headers=h)).json()
    step_types_l4 = [s["type"] for s in st4["steps"]]
    assert "listening_choice" in step_types_l4
    assert "type_word" in step_types_l4
    assert "chat_dialogue" in step_types_l4
    steps_l4 = list(st4["steps"])
    idx = 0
    while idx < len(steps_l4):
        ans = _expected_answer_for_step(curr, "greetings", "greetings_l4_context", steps_l4[idx])
        sr = (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l4_context/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).json()
        if sr.get("appended_step"):
            steps_l4.append(sr["appended_step"])
        idx += 1
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l4_context/complete", headers=h)).json()["passed"] is True

    # 5. Stage 6 Checkpoint FAIL (< 70%) keeps Topic 2 locked — AND tap-to-peek word hints stay available!
    cp_fail = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/start", headers=h)).json()
    assert any(len(s.get("peek_words", [])) > 0 for s in cp_fail["steps"]), "Checkpoint must allow tap-to-peek word hints!"
    for s in cp_fail["steps"]:
        assert "expected" not in s, "Checkpoint must never leak expected answer!"
    steps_cpf = list(cp_fail["steps"])
    idx = 0
    while idx < len(steps_cpf):
        sr = (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l5_checkpoint/step",
                headers=h,
                json={"step_index": idx, "answer": "wrong_answer"},
            )
        ).json()
        if sr.get("appended_step"):
            steps_cpf.append(sr["appended_step"])
        idx += 1
    res_fail = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/complete", headers=h)).json()
    assert res_fail["passed"] is False
    assert (await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)).status_code == 403

    # 6. Stage 6 Checkpoint PASS (>= 70%) unlocks Topic 2 & confirms multi-context mastered words!
    cp_pass = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l5_checkpoint/start",
            headers=h,
            json={"restart": True},
        )
    ).json()
    for idx, s in enumerate(cp_pass["steps"]):
        ans = _expected_answer_for_step(curr, "greetings", "greetings_l5_checkpoint", s)
        assert (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l5_checkpoint/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).status_code == 200
    res_pass = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/complete", headers=h)).json()
    assert res_pass["passed"] is True
    assert res_pass["topic_completed"] is True

    t2_detail = await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)
    assert t2_detail.status_code == 200

    prof = (await learn_client.get("/api/profile", headers=h)).json()
    assert prof["stats"]["completed_lessons"] >= 5
    assert prof["stats"]["completed_topics"] >= 1
    assert prof["stats"]["mastered_words"] >= 2


@pytest.mark.asyncio
async def test_section_diagnostic_placement_confirmation(learn_client: AsyncClient):
    h = _headers(601004)
    curr = get_content_store().curriculum("ru_en")

    # Initially Section 2 is locked
    path0 = (await learn_client.get("/api/learn/path", headers=h)).json()
    sec2 = path0["sections"][1]
    assert sec2["id"] == "sec_2_people"
    assert sec2["state"] == "locked"
    assert sec2["can_skip_ahead"] is True

    # Start Section 2 Skill Confirmation Test
    pl = (await learn_client.post("/api/learn/sections/sec_2_people/placement/start", headers=h)).json()
    assert len(pl["steps"]) >= 4

    # 1) Failing (< 80%) MUST keep Section 2 locked!
    fail_res = (
        await learn_client.post(
            "/api/learn/sections/sec_2_people/placement/submit",
            headers=h,
            json={"answers": ["wrong"] * len(pl["steps"])},
        )
    ).json()
    assert fail_res["passed"] is False
    assert (await learn_client.get("/api/learn/topics/family", headers=h)).status_code == 403

    # 2) Passing (>= 80%) unlocks Section 2 immediately!
    correct_answers = []
    for st in pl["steps"]:
        found = None
        for tp in curr["sections"][0]["topics"]:
            for les in tp["lessons"]:
                for raw in les["steps"]:
                    if raw["id"] == st["id"]:
                        found = raw["tokens"] if raw["type"] == "sentence_builder" else raw["expected"]
                        break
        correct_answers.append(found or "hello")

    pass_res = (
        await learn_client.post(
            "/api/learn/sections/sec_2_people/placement/submit",
            headers=h,
            json={"answers": correct_answers},
        )
    ).json()
    assert pass_res["passed"] is True
    assert pass_res["accuracy_pct"] >= 80
    assert (await learn_client.get("/api/learn/topics/family", headers=h)).status_code == 200


@pytest.mark.asyncio
async def test_feed_word_intro_4choice_and_3step_scaffolding(learn_client: AsyncClient):
    h = _headers(601005)
    # Main Feed is strictly practice/progression (zero passive teaching cards);
    # topic-scoped study (?topic_id=family) includes interactive 4-choice word_intro!
    main_feed = (await learn_client.get("/api/feed?limit=20", headers=h)).json()["cards"]
    assert len(main_feed) >= 15
    assert all(c["format"] not in ("word_intro", "grammar_card") for c in main_feed)

    feed = (await learn_client.get("/api/feed?topic_id=family&limit=12", headers=h)).json()
    cards = feed["cards"]
    wcard = next((c for c in cards if c.get("format") == "word_intro"), None)
    assert wcard is not None, "Expected a word_intro card in topic-scoped Feed"
    assert len(wcard.get("choice_options", [])) == 4, "word_intro must have 4 interactive choice options"
    assert wcard.get("peek_info") and wcard["peek_info"].get("translation")

    # Find wrong & right indices using content store translation
    right_idx = next(
        (i for i, opt in enumerate(wcard["choice_options"]) if opt.strip().lower() == wcard["translation"].strip().lower()),
        0,
    )
    wrong_indices = [i for i in range(4) if i != right_idx]

    # Attempt 1 wrong -> Stage 1 Nudge (no spoiler!)
    a1 = (
        await learn_client.post(
            "/api/feed/answer",
            headers=h,
            json={"material_id": wcard["id"], "selected_index": wrong_indices[0], "attempt_num": 1},
        )
    ).json()
    assert a1["is_correct"] is False
    assert a1["retry_allowed"] is True
    assert a1["scaffold_stage"] == 1
    assert a1["correct_display"] == ""
    assert a1["nudge"]

    # Attempt 2 wrong -> Stage 2 Hint 50/50 (eliminates extra wrong option, still no spoiler!)
    a2 = (
        await learn_client.post(
            "/api/feed/answer",
            headers=h,
            json={"material_id": wcard["id"], "selected_index": wrong_indices[1], "attempt_num": 2},
        )
    ).json()
    assert a2["is_correct"] is False
    assert a2["retry_allowed"] is True
    assert a2["scaffold_stage"] == 2
    assert a2["correct_display"] == ""
    assert a2["extra_eliminated_index"] is not None

    # Attempt 3 wrong -> Stage 3 Interactive Breakdown!
    a3 = (
        await learn_client.post(
            "/api/feed/answer",
            headers=h,
            json={"material_id": wcard["id"], "selected_index": wrong_indices[2], "attempt_num": 3},
        )
    ).json()
    assert a3["is_correct"] is False
    assert a3["scaffold_stage"] == 3
    assert a3["interactive_breakdown"] is not None
    assert a3["interactive_breakdown"]["left"] and a3["interactive_breakdown"]["right"]

    # Now pick the right option -> succeeds and awards mastery progress!
    ok = (
        await learn_client.post(
            "/api/feed/answer",
            headers=h,
            json={"material_id": wcard["id"], "selected_index": right_idx, "attempt_num": 1},
        )
    ).json()
    assert ok["is_correct"] is True

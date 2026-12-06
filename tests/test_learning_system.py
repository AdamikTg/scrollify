"""End-to-end tests for Scrollify's structured Duolingo-style Learning System:
- Sequential Sections -> Topics -> Lessons with strict server-side prerequisite locks (403)
- 5-Stage flow: Vocab Intro -> Grammar Intro -> Practice -> Checkpoint (>=70% pass) -> Results
- Anti-cheat: expected answers stripped from client payloads
- Mid-lesson progress persistence & exact step resume
- Adaptive error memory & SM-2 Spaced Repetition injecting weak words into subsequent practice
- Profile stats synchronization across multiple distinct learner profiles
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


def _expected_answer_for(curriculum: dict, topic_id: str, lesson_id: str, step_id: str):
    for sec in curriculum["sections"]:
        for tp in sec["topics"]:
            if tp["id"] != topic_id:
                continue
            for les in tp["lessons"]:
                if les["id"] != lesson_id:
                    continue
                for st in les["steps"]:
                    if st["id"] == step_id:
                        if st["type"] in ("vocab_intro", "grammar_intro"):
                            return {"acknowledged": True}
                        if st["type"] == "match_pairs":
                            return {p["key"]: p["right"] for p in st["pairs"]}
                        if st["type"] == "sentence_builder":
                            return st["tokens"]
                        return st["expected"]
    return None


@pytest.mark.asyncio
async def test_locked_topics_and_lessons_enforced_server_side(learn_client: AsyncClient):
    h = _headers(501001)
    r = await learn_client.get("/api/learn/path", headers=h)
    assert r.status_code == 200
    data = r.json()
    assert len(data["sections"]) == 5
    sec1 = data["sections"][0]
    t1, t2 = sec1["topics"][0], sec1["topics"][1]
    assert t1["id"] == "greetings" and t1["state"] == "current"
    assert t2["id"] == "pronouns_to_be" and t2["state"] == "locked"

    # Attempting to open locked topic or locked lesson MUST return 403!
    assert (await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/pronouns_to_be/pronouns_to_be_l1_words/start", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/start", headers=h)).status_code == 403
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/start", headers=h)).status_code == 403


@pytest.mark.asyncio
async def test_full_topic_cycle_resume_adaptive_mistakes_and_unlock(learn_client: AsyncClient):
    h = _headers(501002)
    curr = get_content_store().curriculum("ru_en")

    # 1. Start Lesson 1 (Vocab Intro) — verify answers are NOT leaked on exercises!
    st1 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/start", headers=h)).json()
    assert st1["current_step_index"] == 0
    assert st1["steps"][0]["type"] == "vocab_intro"
    for s in st1["steps"]:
        if s["type"] not in ("vocab_intro", "grammar_intro"):
            assert "expected" not in s, "Expected answer leaked to client!"

    # Complete first 2 teaching steps, then simulate closing & reopening app (resume test!)
    for idx in (0, 1):
        res = await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": idx, "answer": {"acknowledged": True}},
        )
        assert res.status_code == 200

    resumed = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/start", headers=h)).json()
    assert resumed["current_step_index"] == 2, "Mid-lesson resume did not restore exact step!"

    # Intentionally get step 2 WRONG so system records a real mistake on word "hello"
    wrong_res = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": 2, "answer": "заведомо неверный перевод"},
        )
    ).json()
    assert wrong_res["is_correct"] is False
    assert wrong_res["expected"] != ""
    assert wrong_res["explanation"] != ""

    # Finish remaining steps of Lesson 1 correctly
    for idx in range(3, len(st1["steps"])):
        ans = _expected_answer_for(curr, "greetings", "greetings_l1_words", st1["steps"][idx]["id"])
        sr = await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l1_words/step",
            headers=h,
            json={"step_index": idx, "answer": ans},
        )
        assert sr.status_code == 200

    # Complete Lesson 1 -> real results + oranges + Lesson 2 unlocked!
    comp1 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l1_words/complete", headers=h)).json()
    assert comp1["passed"] is True
    assert comp1["wrong_count"] == 1
    assert comp1["correct_count"] == 2
    assert comp1["oranges_awarded"] > 0
    assert len(comp1["learned_words"]) >= 4
    assert any("hello" in rec for rec in comp1["recommendations"])

    # 2. Complete Lesson 2 (Grammar)
    st2 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/start", headers=h)).json()
    assert st2["steps"][0]["type"] == "grammar_intro"
    for idx, s in enumerate(st2["steps"]):
        ans = _expected_answer_for(curr, "greetings", "greetings_l2_grammar", s["id"])
        r = await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l2_grammar/step",
            headers=h,
            json={"step_index": idx, "answer": ans},
        )
        assert r.status_code == 200
    comp2 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l2_grammar/complete", headers=h)).json()
    assert comp2["passed"] is True
    assert len(comp2["learned_rules"]) >= 1

    # 3. Start Lesson 3 (Practice) — verify adaptive engine remembers our mistake ("hello") and injects review!
    st3 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l3_practice/start", headers=h)).json()
    adaptive_injected = [s for s in st3["steps"] if s.get("is_adaptive_review")]
    assert len(adaptive_injected) >= 1, "Mistaken word was NOT adaptively injected into subsequent practice!"

    for idx, s in enumerate(st3["steps"]):
        ans = _expected_answer_for(curr, "greetings", "greetings_l3_practice", s["id"])
        if ans is None:
            ans = "hello" if s["type"] == "translate_ru_en" else "привет / здравствуйте"
        r = await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l3_practice/step",
            headers=h,
            json={"step_index": idx, "answer": ans},
        )
        assert r.status_code == 200
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l3_practice/complete", headers=h)).json()["passed"] is True

    # 4. Complete Lesson 4 (Dialogue & Listening)
    st4 = (await learn_client.post("/api/learn/lessons/greetings/greetings_l4_context/start", headers=h)).json()
    for idx, s in enumerate(st4["steps"]):
        ans = _expected_answer_for(curr, "greetings", "greetings_l4_context", s["id"])
        if ans is None:
            ans = "hello" if s["type"] == "translate_ru_en" else "привет / здравствуйте"
        assert (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l4_context/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).status_code == 200
    assert (await learn_client.post("/api/learn/lessons/greetings/greetings_l4_context/complete", headers=h)).json()["passed"] is True

    # 5. Checkpoint FAIL scenario (< 70%) MUST NOT unlock Topic 2!
    cp_fail = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/start", headers=h)).json()
    for idx in range(len(cp_fail["steps"])):
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l5_checkpoint/step",
            headers=h,
            json={"step_index": idx, "answer": "wrong_answer"},
        )
    res_fail = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/complete", headers=h)).json()
    assert res_fail["passed"] is False
    assert res_fail["accuracy_pct"] == 0
    assert (await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)).status_code == 403

    # 6. Checkpoint PASS scenario (>= 70%) MUST unlock Topic 2 & sync Profile!
    cp_pass = (
        await learn_client.post(
            "/api/learn/lessons/greetings/greetings_l5_checkpoint/start",
            headers=h,
            json={"restart": True},
        )
    ).json()
    for idx, s in enumerate(cp_pass["steps"]):
        ans = _expected_answer_for(curr, "greetings", "greetings_l5_checkpoint", s["id"])
        assert (
            await learn_client.post(
                "/api/learn/lessons/greetings/greetings_l5_checkpoint/step",
                headers=h,
                json={"step_index": idx, "answer": ans},
            )
        ).status_code == 200
    res_pass = (await learn_client.post("/api/learn/lessons/greetings/greetings_l5_checkpoint/complete", headers=h)).json()
    assert res_pass["passed"] is True
    assert res_pass["accuracy_pct"] == 100
    assert res_pass["topic_completed"] is True

    # Topic 2 ("pronouns_to_be") is now UNLOCKED!
    t2_detail = await learn_client.get("/api/learn/topics/pronouns_to_be", headers=h)
    assert t2_detail.status_code == 200
    assert t2_detail.json()["topic"]["state"] == "current"

    # Profile stats reflect real synced progress!
    prof = (await learn_client.get("/api/profile", headers=h)).json()
    assert prof["stats"]["completed_lessons"] >= 5
    assert prof["stats"]["completed_topics"] >= 1
    assert prof["stats"]["mastered_words"] >= 4
    assert prof["user"]["oranges_balance"] >= 50


@pytest.mark.asyncio
async def test_user_isolation_and_en_ru_direction(learn_client: AsyncClient):
    # Another brand-new user switching to EN->RU must have completely isolated progress & Russian curriculum
    h_en = _headers(501003)
    await learn_client.patch("/api/settings", headers=h_en, json={"ui_language": "en"})
    path = (await learn_client.get("/api/learn/path", headers=h_en)).json()
    assert path["direction"] == "en_ru"
    assert path["sections"][0]["topics"][0]["id"] == "ru_greetings"
    assert path["sections"][0]["topics"][0]["state"] == "current"
    assert path["sections"][0]["topics"][1]["state"] == "locked"
    assert path["adaptive_summary"]["completed_lessons"] == 0

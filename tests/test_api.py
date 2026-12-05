from __future__ import annotations

import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.models import DailyUsage, MaterialProgress, SavedMaterial, Subscription, User
from backend.app.security import verify_telegram_init_data
from backend.app.services.limits import user_local_date


@pytest_asyncio.fixture
async def test_env():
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

    app.dependency_overrides[get_db] = _override_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, session_factory

    await engine.dispose()


def _build_signed_init_data(bot_token: str, user_dict: dict) -> str:
    params = {
        "auth_date": str(int(time.time())),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps(user_dict, separators=(",", ":")),
    }
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(params.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    sig = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
    params["hash"] = sig
    return urlencode(params)


def test_telegram_init_data_hmac_verification():
    token = "123456:TEST_BOT_TOKEN_SECRET"
    init_data = _build_signed_init_data(
        token, {"id": 777123, "username": "capy_tester", "first_name": "Capy"}
    )
    payload = verify_telegram_init_data(init_data, token)
    assert payload.telegram_id == 777123
    assert payload.username == "capy_tester"

    # Tampered initData must fail
    tampered = init_data.replace("capy_tester", "evil_hacker")
    with pytest.raises(Exception):
        verify_telegram_init_data(tampered, token)


@pytest.mark.asyncio
async def test_onboarding_diagnostic_and_dual_language_progress(test_env):
    client, _ = test_env
    headers = {"X-Dev-User-Id": "1001"}

    boot = (await client.get("/api/bootstrap", headers=headers)).json()
    assert len(boot["user"]["scrollify_id"]) == 7
    assert boot["user"]["scrollify_id"].isdigit()
    assert boot["user"]["onboarding_completed"] is False

    # Complete onboarding in RU -> EN
    onb = (
        await client.post(
            "/api/onboarding",
            headers=headers,
            json={"ui_language": "ru", "age_group": "18_24", "declared_level": 2},
        )
    ).json()
    assert onb["user"]["onboarding_completed"] is True
    assert onb["user"]["direction"] == "ru_en"

    # Adaptive diagnostic 10 questions
    answered = []
    for step in range(10):
        res = (await client.post("/api/diagnostic/next", headers=headers, json={"answered": answered})).json()
        assert res["done"] is False
        q = res["question"]
        answered.append({"question_id": q["id"], "selected_index": 0})

    done_res = (await client.post("/api/diagnostic/complete", headers=headers, json={"answered": answered})).json()
    assert "skills" in done_res
    assert "recommended_topics" in done_res
    assert "route" in done_res
    assert done_res["oranges_bonus"] > 0

    # Switch to EN -> RU and verify RU->EN progress stays untouched
    await client.patch("/api/settings", headers=headers, json={"ui_language": "en"})
    boot_en = (await client.get("/api/bootstrap", headers=headers)).json()
    assert boot_en["user"]["direction"] == "en_ru"
    assert boot_en["user"]["diagnostic_completed"] is False  # separate per direction!

    await client.patch("/api/settings", headers=headers, json={"ui_language": "ru"})
    boot_ru = (await client.get("/api/bootstrap", headers=headers)).json()
    assert boot_ru["user"]["diagnostic_completed"] is True


@pytest.mark.asyncio
async def test_free_daily_swipe_limit_and_save_limit_and_expiry_preservation(test_env):
    client, _ = test_env
    headers = {"X-Dev-User-Id": "2002", "X-Timezone-Offset": "180"}

    feed = (await client.get("/api/feed?limit=30", headers=headers)).json()
    cards = feed["cards"]
    assert len(cards) >= 22

    # 20 free swipes succeed, 21st hits daily limit (no oranges awarded for swipes!)
    for i in range(20):
        r = (
            await client.post(
                "/api/feed/swipe",
                headers=headers,
                json={"to_material_id": cards[i]["id"], "position_index": i + 1},
            )
        ).json()
        assert r["allowed"] is True

    r21 = (
        await client.post(
            "/api/feed/swipe",
            headers=headers,
            json={"to_material_id": cards[20]["id"], "position_index": 21},
        )
    ).json()
    assert r21["allowed"] is False
    assert r21["limit_reached"] is True

    boot_after_swipes = (await client.get("/api/bootstrap", headers=headers)).json()
    assert boot_after_swipes["user"]["oranges_balance"] == 0  # swipes never farm oranges!

    # Activate Premium via sandbox -> unlimited swipes & >20 saves allowed
    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "activate"})
    r21_prem = (
        await client.post(
            "/api/feed/swipe",
            headers=headers,
            json={"to_material_id": cards[20]["id"], "position_index": 21},
        )
    ).json()
    assert r21_prem["allowed"] is True

    # Save 22 items while Premium
    for i in range(22):
        sr = (await client.post("/api/saved/toggle", headers=headers, json={"material_id": cards[i]["id"]})).json()
        assert sr["saved"] is True

    # Expire Premium: ALL 22 saved items must be preserved, but adding a 23rd is blocked until < 20!
    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "expire"})
    saved_after = (await client.get("/api/saved", headers=headers)).json()
    assert saved_after["limits"]["saved_total"] == 22
    assert saved_after["limits"]["can_save_more"] is False

    r_block = (await client.post("/api/saved/toggle", headers=headers, json={"material_id": cards[22]["id"]})).json()
    assert r_block["saved"] is False
    assert r_block["limit_reached"] is True

    # Free user cannot access pet endpoints (403)
    pet_name_resp = await client.post("/api/pet/name", headers=headers, json={"name": "Мочи"})
    assert pet_name_resp.status_code == 403


@pytest.mark.asyncio
async def test_pet_auto_feed_oranges_anti_abuse_shop_slots_and_delete(test_env):
    client, _ = test_env
    headers = {"X-Dev-User-Id": "3003"}

    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "activate"})
    named = (await client.post("/api/pet/name", headers=headers, json={"name": "Булочка"})).json()
    assert named["pet"]["name"] == "Булочка"

    # Find quiz cards and answer correctly to earn oranges + auto-feed
    feed = (await client.get("/api/feed?limit=50", headers=headers)).json()
    quizzes = [c for c in feed["cards"] if c["format"] in ("standard_quiz", "chat_dialogue", "image_guess_mcq")]
    assert len(quizzes) >= 6

    first_q = quizzes[0]
    ans1 = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": first_q["id"], "selected_index": first_q["correct_index"], "hints_used": 0, "first_try": True},
        )
    ).json()
    assert ans1["is_correct"] is True
    assert ans1["reward"]["oranges_awarded"] == 5
    assert ans1["reward"]["fed"] is True

    # Anti-abuse: immediately repeating the exact same quiz gives 0 oranges and no extra feed!
    ans1_repeat = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": first_q["id"], "selected_index": first_q["correct_index"], "hints_used": 0, "first_try": True},
        )
    ).json()
    assert ans1_repeat["reward"]["oranges_awarded"] == 0
    assert ans1_repeat["reward"]["fed"] is False

    # Answer 4 more distinct quizzes to earn enough oranges for accessories & toys
    for q in quizzes[1:6]:
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": q["id"], "selected_index": q["correct_index"], "hints_used": 0, "first_try": True},
        )

    # Buy & equip head accessory (20 oranges)
    buy_res = await client.post("/api/pet/shop/buy", headers=headers, json={"item_id": "acc_yuzu_hat"})
    assert buy_res.status_code == 200
    eq_res = (await client.post("/api/pet/equip", headers=headers, json={"item_id": "acc_yuzu_hat", "equip": True})).json()
    assert eq_res["pet"]["equipped_accessories"]["head"] == "acc_yuzu_hat"

    # Mood easing check
    mood_res = (await client.post("/api/mood", headers=headers, json={"mood": "tired"})).json()
    assert mood_res["easing_active"] is True

    # Account deletion
    del_res = (await client.delete("/api/account", headers=headers)).json()
    assert del_res["deleted"] is True


@pytest.mark.asyncio
async def test_six_stage_topic_progression_and_materials_sync(test_env):
    """
    Programmatically verify the 6-stage learning progression inside each topic
    and direct synchronization between Main Feed and Materials topic states:
      1. New words -> 2. Grammar rules -> 3. Usage examples ->
      4. Basic practice -> 5. Interactive practice -> 6. Final check.
    """
    client, _ = test_env
    headers = {"X-Dev-User-Id": "4004"}
    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "activate"})

    # 1. Inspect initial Main Feed for a fresh user
    feed1 = (await client.get("/api/feed?limit=40", headers=headers)).json()
    cards = feed1["cards"]
    assert len(cards) >= 10
    first_topic = cards[0]["topic_id"]

    # Collect contiguous cards belonging to the active first topic
    topic_block = []
    for c in cards:
        if c["topic_id"] != first_topic:
            break
        topic_block.append(c)

    stages = [c["learning_stage"] for c in topic_block]
    # Must stay monotonically non-decreasing (1 -> 2 -> 3 -> 4 -> 5 -> 6)
    assert stages == sorted(stages), f"Stages out of pedagogical order: {stages}"
    # Must teach material (1, 2, 3) BEFORE graded practice (4, 5, 6)
    assert stages[0] == 1
    assert set(stages) >= {1, 2, 3, 4, 5, 6}, f"Missing stages in topic {first_topic}: {set(stages)}"
    first_practice_idx = next(i for i, s in enumerate(stages) if s >= 4)
    assert all(s <= 3 for s in stages[:first_practice_idx])
    assert stages[-1] == 6

    # 2. Swipe through teaching cards (Stages 1..3) -> Materials marks topic in_progress
    teaching_cards = [c for c in topic_block if c["learning_stage"] <= 3]
    for i, tc in enumerate(teaching_cards):
        next_id = topic_block[min(i + 1, len(topic_block) - 1)]["id"]
        await client.post(
            "/api/feed/swipe",
            headers=headers,
            json={"from_material_id": tc["id"], "to_material_id": next_id, "position_index": i + 1},
        )

    map_mid = (await client.get("/api/materials/map", headers=headers)).json()
    node_mid = next(n for n in map_mid["nodes"] if n["id"] == first_topic)
    assert node_mid["state"] == "in_progress"
    assert node_mid["progress_pct"] > 0
    assert node_mid["current_stage"] >= 4

    # 3. Make 2 mistakes on a Stage 4/5 graded card -> verify mistake & refresher resurface before Stage 6
    graded_cards = [c for c in topic_block if c["learning_stage"] >= 4]
    mcq_card = next(
        c for c in graded_cards if c["format"] in ("standard_quiz", "chat_dialogue", "image_guess_mcq")
    )
    wrong_idx = 0 if mcq_card["correct_index"] != 0 else 1
    for _ in range(2):
        r_wrong = (
            await client.post(
                "/api/feed/answer",
                headers=headers,
                json={"material_id": mcq_card["id"], "selected_index": wrong_idx},
            )
        ).json()
        assert r_wrong["is_correct"] is False

    feed_remediate = (await client.get(f"/api/feed?topic_id={first_topic}&limit=30", headers=headers)).json()["cards"]
    ids_rem = [c["id"] for c in feed_remediate]
    assert mcq_card["id"] in ids_rem
    final_cards = [c for c in feed_remediate if c["learning_stage"] == 6]
    if final_cards:
        assert ids_rem.index(mcq_card["id"]) < ids_rem.index(final_cards[0]["id"])
    # Teaching refresher (Stage 1 or 2) must appear before the struggling card
    assert feed_remediate[0]["learning_stage"] in (1, 2)

    # 4. Master all graded cards of the topic -> Materials flips to completed & Feed advances to next topic
    for gc in graded_cards:
        fmt = gc["format"]
        if fmt in ("standard_quiz", "chat_dialogue", "image_guess_mcq"):
            payload = {"material_id": gc["id"], "selected_index": gc["correct_index"]}
        elif fmt == "image_guess_input":
            payload = {"material_id": gc["id"], "text_answer": gc["accepted_answers"][0]}
        elif fmt == "sentence_builder":
            payload = {"material_id": gc["id"], "tokens_answer": gc["correct_tokens"]}
        elif fmt == "two_columns":
            payload = {"material_id": gc["id"], "matched_pairs": [[p["left"], p["right"]] for p in gc["pairs"]]}
        else:
            continue
        ans = (await client.post("/api/feed/answer", headers=headers, json=payload)).json()
        assert ans["is_correct"] is True, f"Failed answering {gc['id']} ({fmt}): {ans}"

    map_done = (await client.get("/api/materials/map", headers=headers)).json()
    node_done = next(n for n in map_done["nodes"] if n["id"] == first_topic)
    assert node_done["state"] == "completed", f"Expected completed, got {node_done}"
    assert node_done["progress_pct"] >= 80

    # Main feed now leads with the next uncompleted topic, starting cleanly at Stage 1!
    feed_next = (await client.get("/api/feed?limit=40", headers=headers)).json()
    assert feed_next["cards"][0]["topic_id"] != first_topic
    assert feed_next["cards"][0]["learning_stage"] == 1


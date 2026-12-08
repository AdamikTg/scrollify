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
    End-to-end verification of Scrollify's educational architecture:
      1. Server-enforced topic lock (HTTP 403 on locked prerequisite-dependent topics).
      2. Strict taught-before-tested progression (Phase 0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6).
      3. Viewing cards alone NEVER completes a topic; heavy hints don't grant independent mastery.
      4. Mistakes resurface teaching refresher + remediation before Phase 6 Final Check.
      5. Real mastery + passing Final Check marks topic completed, unlocks dependent topics,
         and persists cleanly across app reload/restart.
    """
    client, _ = test_env
    headers = {"X-Dev-User-Id": "4004"}
    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "activate"})

    # 1. Fresh beginner map: entry topics available, dependent topics strictly locked on server!
    map_init = (await client.get("/api/materials/map", headers=headers)).json()
    nodes_init = {n["id"]: n for n in map_init["nodes"]}
    assert nodes_init["family"]["state"] == "available"
    assert nodes_init["friends"]["state"] == "locked"
    assert nodes_init["friends"]["is_locked"] is True
    assert "Семья" in nodes_init["friends"]["unlock_requirement_ru"]
    assert nodes_init["clothing"]["state"] == "locked"

    # Server refuses direct open of locked topic with HTTP 403
    locked_resp = await client.get("/api/feed?topic_id=friends", headers=headers)
    assert locked_resp.status_code == 403
    assert locked_resp.json()["detail"]["code"] == "topic_locked"

    # 2a. Main Feed ("Лента") delivers ONLY interactive practice & progression (NO passive teaching cards!)
    main_feed = (await client.get("/api/feed?limit=40", headers=headers)).json()
    main_cards = main_feed["cards"]
    assert len(main_cards) >= 10
    assert all(c["format"] not in ("word_intro", "grammar_card") for c in main_cards), (
        "Main Feed must only serve practice/progression tasks; teaching belongs in Lessons!"
    )
    assert all(c["learning_phase"] >= 1 for c in main_cards)

    # 2b. Topic-scoped Feed (?topic_id=family) preserves full Phase 0 -> 6 pedagogical progression
    feed1 = (await client.get("/api/feed?topic_id=family&limit=40", headers=headers)).json()
    cards = feed1["cards"]
    assert len(cards) >= 10
    first_topic = cards[0]["topic_id"]
    assert first_topic == "family"

    topic_block = []
    for c in cards:
        if c["topic_id"] != first_topic:
            break
        topic_block.append(c)

    phases = [c["learning_phase"] for c in topic_block]
    # Must stay monotonically non-decreasing (0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6)
    assert phases == sorted(phases), f"Phases out of pedagogical order: {phases}"
    assert phases[0] == 0
    assert {0, 1, 2, 3, 4, 5, 6}.issubset(set(phases)), f"Missing phases in {first_topic}: {set(phases)}"
    assert phases[-1] == 6

    # 3. Feed swiping is completely FREE (even past unstudied cards!), while passive swiping NEVER completes topic!
    teaching_cards = [c for c in topic_block if c["learning_phase"] == 0]
    free_swipe_try = (
        await client.post(
            "/api/feed/swipe",
            headers=headers,
            json={"from_material_id": teaching_cards[0]["id"], "to_material_id": topic_block[1]["id"], "position_index": 1},
        )
    ).json()
    assert free_swipe_try["allowed"] is True

    for i, tc in enumerate(teaching_cards):
        await client.post("/api/feed/study", headers=headers, json={"material_id": tc["id"]})
        next_id = topic_block[min(i + 1, len(topic_block) - 1)]["id"]
        sw = await client.post(
            "/api/feed/swipe",
            headers=headers,
            json={"from_material_id": tc["id"], "to_material_id": next_id, "position_index": i + 1},
        )
        assert sw.json()["allowed"] is True

    map_mid = (await client.get("/api/materials/map", headers=headers)).json()
    node_mid = next(n for n in map_mid["nodes"] if n["id"] == first_topic)
    assert node_mid["state"] == "in_progress"
    assert 0 < node_mid["progress_pct"] <= 30  # passive viewing alone never completes topic!
    assert node_mid["current_phase"] >= 1

    # 4. Heavy hint usage (3 hints) gives scaffolded credit, NOT independent mastery
    graded_cards = [c for c in topic_block if c["learning_phase"] >= 1]
    rec_card = next(c for c in graded_cards if c["learning_phase"] == 1)
    hinted_ans = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": rec_card["id"], "selected_index": rec_card["correct_index"], "hints_used": 3},
        )
    ).json()
    assert hinted_ans["is_correct"] is True
    assert hinted_ans["is_mastered"] is False  # heavy hints do not grant independent mastery!

    # 5. Make mistakes on a practice card -> teaching refresher resurfaces BEFORE Stage 6 Final Check
    chat_card = next(c for c in graded_cards if c["format"] == "chat_dialogue")
    wrong_idx = 0 if chat_card["correct_index"] != 0 else 1
    r_wrong = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": chat_card["id"], "selected_index": wrong_idx},
        )
    ).json()
    assert r_wrong["is_correct"] is False

    feed_remediate = (await client.get(f"/api/feed?topic_id={first_topic}&limit=30", headers=headers)).json()["cards"]
    ids_rem = [c["id"] for c in feed_remediate]
    final_card = next(c for c in graded_cards if c["learning_phase"] == 6)
    assert ids_rem.index(chat_card["id"]) < ids_rem.index(final_card["id"])
    # Teaching refresher (Phase 0) injected before the struggling chat card
    assert any(c["learning_phase"] == 0 for c in feed_remediate[: ids_rem.index(chat_card["id"])])

    # 6. Master all graded cards of 'family' (2 clean passes on cards that had mistakes/heavy hints)
    for gc in graded_cards:
        fmt = gc["format"]
        if fmt in ("standard_quiz", "chat_dialogue", "image_guess_mcq"):
            payload = {"material_id": gc["id"], "selected_index": gc["correct_index"], "hints_used": 0}
        elif fmt == "image_guess_input":
            payload = {"material_id": gc["id"], "text_answer": gc["accepted_answers"][0], "hints_used": 0}
        elif fmt == "sentence_builder":
            payload = {"material_id": gc["id"], "tokens_answer": gc["correct_tokens"], "hints_used": 0}
        elif fmt == "two_columns":
            payload = {"material_id": gc["id"], "matched_pairs": [[p["left"], p["right"]] for p in gc["pairs"]], "hints_used": 0}
        else:
            continue
        ans = (await client.post("/api/feed/answer", headers=headers, json=payload)).json()
        assert ans["is_correct"] is True, f"Failed answering {gc['id']} ({fmt}): {ans}"
        if not ans["is_mastered"]:
            ans2 = (await client.post("/api/feed/answer", headers=headers, json=payload)).json()
            assert ans2["is_correct"] is True

    # 7. Verify 'family' is completed, dependent 'friends' & 'appearance' unlocked, 'clothing' still locked!
    map_done = (await client.get("/api/materials/map", headers=headers)).json()
    nodes_done = {n["id"]: n for n in map_done["nodes"]}
    assert nodes_done["family"]["state"] == "completed"
    assert nodes_done["family"]["final_check_passed"] is True
    assert nodes_done["friends"]["state"] == "available"
    assert nodes_done["friends"]["is_locked"] is False
    assert nodes_done["appearance"]["state"] == "available"
    assert nodes_done["clothing"]["state"] == "locked"  # requires 'appearance'!

    # Unlocked dependent topic now opens cleanly (HTTP 200)
    friends_resp = await client.get("/api/feed?topic_id=friends", headers=headers)
    assert friends_resp.status_code == 200
    assert friends_resp.json()["cards"][0]["learning_phase"] == 0

    # 8. Simulated restart persistence: fresh profile + map + feed resume at next unlocked frontier (NOT completed family!)
    prof_restart = (await client.get("/api/profile", headers=headers)).json()
    assert prof_restart["stats"]["total_correct_answers"] >= len(graded_cards)
    assert prof_restart["stats"]["completed_topics"] >= 1
    feed_next = (await client.get("/api/feed?limit=40", headers=headers)).json()
    assert feed_next["cards"][0]["topic_id"] != first_topic
    assert feed_next["cards"][0]["learning_phase"] >= 1
    assert all(c["format"] not in ("word_intro", "grammar_card") for c in feed_next["cards"])


@pytest.mark.asyncio
async def test_diagnostic_placement_credits_foundations_for_strong_learner(test_env):
    """Strong diagnostic performance credits foundational topics and unlocks frontier topics automatically."""
    client, _ = test_env
    headers = {"X-Dev-User-Id": "4005"}
    await client.post(
        "/api/onboarding",
        headers=headers,
        json={"ui_language": "ru", "age_group": "25_34", "declared_level": 3},
    )

    # Answer all 10 diagnostic questions correctly using the content store's correct_index
    from backend.app.services.content_loader import get_content_store

    diag_bank = {q["id"]: q for q in get_content_store().diagnostic_bank("ru_en")}
    answered = []
    for _ in range(10):
        res = (await client.post("/api/diagnostic/next", headers=headers, json={"answered": answered})).json()
        if res["done"]:
            break
        q = res["question"]
        answered.append({"question_id": q["id"], "selected_index": diag_bank[q["id"]]["correct_index"]})

    done_res = (await client.post("/api/diagnostic/complete", headers=headers, json={"answered": answered})).json()
    assert done_res["estimated_level"] >= 3

    map_res = (await client.get("/api/materials/map", headers=headers)).json()
    nodes = {n["id"]: n for n in map_res["nodes"]}
    # Foundational A1 topics credited automatically -> strong user isn't forced to grind A1 basics!
    assert nodes["family"]["unlocked_by_diagnostic"] is True
    assert nodes["family"]["state"] == "completed"
    assert nodes["grammar"]["state"] == "completed"
    # Higher frontier topics are unlocked directly
    assert nodes["trips_stays"]["state"] == "available" or nodes["modals_clauses"]["state"] == "available"
    # Main feed skips credited A1 basics and starts on the learner's real frontier!
    feed = (await client.get("/api/feed?limit=30", headers=headers)).json()
    assert feed["cards"][0]["topic_id"] not in ("family", "grammar")


@pytest.mark.asyncio
async def test_pet_rugs_shop_categories_and_no_glasses(test_env):
    """Verify zero glasses exist, shop has 2 clean categories (accessories & rugs), and rugs equip/swap cleanly."""
    client, session_factory = test_env
    headers = {"X-Dev-User-Id": "5005"}
    await client.post("/api/subscription/test-sandbox", headers=headers, json={"action": "activate"})
    await client.post("/api/pet/name", headers=headers, json={"name": "Мочи"})

    # Give user enough oranges to buy multiple rugs + an accessory
    async with session_factory() as s:
        from sqlalchemy import select

        u = (await s.execute(select(User).where(User.telegram_id == 5005))).scalar_one()
        u.oranges_balance = 300
        await s.commit()

    pet_res = (await client.get("/api/pet", headers=headers)).json()
    shop = pet_res["shop"]
    shop_ids = {it["id"] for it in shop}

    # Zero glasses anywhere in catalog
    assert "acc_sun_glasses" not in shop_ids
    assert "acc_round_glasses" not in shop_ids
    assert all(it.get("slot") != "eyes" for it in shop)

    # Strictly 2 categories: accessories & rugs
    categories = {it["category"] for it in shop}
    assert categories == {"accessories", "rugs"}
    rugs = [it for it in shop if it["category"] == "rugs"]
    assert len(rugs) == 6
    assert "rug_city_roads" in {r["id"] for r in rugs}
    assert pet_res["pet"]["equipped_rug"] is None

    # Buy & equip head accessory + sunny yellow rug + city roads rug
    assert (await client.post("/api/pet/shop/buy", headers=headers, json={"item_id": "acc_bucket_hat"})).status_code == 200
    assert (await client.post("/api/pet/shop/buy", headers=headers, json={"item_id": "rug_sunny_yellow"})).status_code == 200
    assert (await client.post("/api/pet/shop/buy", headers=headers, json={"item_id": "rug_city_roads"})).status_code == 200

    eq_hat = (await client.post("/api/pet/equip", headers=headers, json={"item_id": "acc_bucket_hat", "equip": True})).json()
    assert eq_hat["pet"]["equipped_accessories"] == {"head": "acc_bucket_hat"}
    assert eq_hat["pet"]["equipped_rug"] is None

    eq_rug1 = (await client.post("/api/pet/equip", headers=headers, json={"item_id": "rug_sunny_yellow", "equip": True})).json()
    assert eq_rug1["pet"]["equipped_rug"] == "rug_sunny_yellow"
    # Equipping a rug does NOT pollute or alter equipped_accessories!
    assert eq_rug1["pet"]["equipped_accessories"] == {"head": "acc_bucket_hat"}

    # Swap directly to City Roads playmat
    eq_rug2 = (await client.post("/api/pet/equip", headers=headers, json={"item_id": "rug_city_roads", "equip": True})).json()
    assert eq_rug2["pet"]["equipped_rug"] == "rug_city_roads"
    assert eq_rug2["pet"]["equipped_accessories"] == {"head": "acc_bucket_hat"}
    storage_by_id = {it["id"]: it for it in eq_rug2["storage"]}
    assert storage_by_id["rug_city_roads"]["equipped"] is True
    assert storage_by_id["rug_sunny_yellow"]["equipped"] is False

    # Unequip rug -> None, hat untouched
    un_rug = (await client.post("/api/pet/equip", headers=headers, json={"item_id": "rug_city_roads", "equip": False})).json()
    assert un_rug["pet"]["equipped_rug"] is None
    assert un_rug["pet"]["equipped_accessories"] == {"head": "acc_bucket_hat"}




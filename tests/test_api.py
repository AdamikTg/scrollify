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

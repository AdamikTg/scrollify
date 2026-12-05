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
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from backend.app.config import Settings, get_settings
from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.models import Subscription, SubscriptionPurchase, User

ADMIN_TG_ID = 7842359858
TEST_BOT_TOKEN = "999999:TEST_ADMIN_BOT_TOKEN"


def _signed_init_data(bot_token: str, user_dict: dict) -> str:
    params = {
        "auth_date": str(int(time.time())),
        "query_id": "AAAdminTestQuery",
        "user": json.dumps(user_dict, separators=(",", ":")),
    }
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(params.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    params["hash"] = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
    return urlencode(params)


@pytest_asyncio.fixture
async def admin_env():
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

    cfg = Settings(
        dev_mode=True,
        allow_test_stars_purchase=True,
        bot_token=TEST_BOT_TOKEN,
        admin_telegram_ids=str(ADMIN_TG_ID),
    )
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_settings] = lambda: cfg

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, session_factory

    await engine.dispose()


@pytest.mark.asyncio
async def test_admin_rbac_enforced_on_server(admin_env):
    client, _ = admin_env

    # Regular user (via HMAC initData) -> is_admin False and 403 on all /api/admin/* routes
    regular_init = _signed_init_data(
        TEST_BOT_TOKEN, {"id": 900001, "username": "regular_learner", "first_name": "Ivan"}
    )
    r_boot = await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": regular_init})
    assert r_boot.status_code == 200
    assert r_boot.json()["user"]["is_admin"] is False

    r_prof = await client.get("/api/profile", headers={"X-Telegram-Init-Data": regular_init})
    assert r_prof.status_code == 200
    assert r_prof.json()["user"]["is_admin"] is False

    for path in ("/api/admin/me", "/api/admin/stats?period=7d", "/api/admin/users", "/api/admin/gifts"):
        r = await client.get(path, headers={"X-Telegram-Init-Data": regular_init})
        assert r.status_code == 403
    r_gift = await client.post(
        "/api/admin/gifts",
        headers={"X-Telegram-Init-Data": regular_init},
        json={"user_id": 1, "days": 30},
    )
    assert r_gift.status_code == 403

    # Verified owner Telegram ID 7842359858 -> is_admin True and 200
    admin_init = _signed_init_data(
        TEST_BOT_TOKEN, {"id": ADMIN_TG_ID, "username": "scrollify_owner", "first_name": "Adam"}
    )
    r_aboot = await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": admin_init})
    assert r_aboot.status_code == 200
    assert r_aboot.json()["user"]["is_admin"] is True

    r_ame = await client.get("/api/admin/me", headers={"X-Telegram-Init-Data": admin_init})
    assert r_ame.status_code == 200
    assert r_ame.json()["telegram_id"] == ADMIN_TG_ID


@pytest.mark.asyncio
async def test_admin_stats_user_search_gift_stacking_and_onetime_claim(admin_env):
    client, session_factory = admin_env

    admin_init = _signed_init_data(
        TEST_BOT_TOKEN, {"id": ADMIN_TG_ID, "username": "adam_admin", "first_name": "Adam"}
    )
    user_init = _signed_init_data(
        TEST_BOT_TOKEN, {"id": 555777, "username": "maria_student", "first_name": "Maria"}
    )
    payer_init = _signed_init_data(
        TEST_BOT_TOKEN, {"id": 666888, "username": "real_payer", "first_name": "Alex"}
    )

    # Boot all three accounts
    assert (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": admin_init})).status_code == 200
    u_boot = (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": user_init})).json()
    p_boot = (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": payer_init})).json()
    target_id = u_boot["user"]["id"]
    target_scrollify_id = u_boot["user"]["scrollify_id"]
    payer_id = p_boot["user"]["id"]

    # Record one REAL Stars purchase (50 Stars) & check Maria also swipes once
    async with session_factory() as db:
        sub = await db.scalar(select(Subscription).where(Subscription.user_id == payer_id))
        now = datetime.now(timezone.utc)
        sub.status = "active"
        sub.source = "paid"
        sub.started_at = now
        sub.expires_at = now + timedelta(days=30)
        db.add(
            SubscriptionPurchase(
                user_id=payer_id,
                plan="premium_30d",
                stars_amount=50,
                duration_days=30,
                telegram_payment_charge_id="xtr_real_001",
                is_sandbox=False,
            )
        )
        await db.commit()

    # Search Maria by username, Telegram ID, and 7-digit Scrollify ID
    for q in ("maria_student", "555777", target_scrollify_id):
        res = await client.get(f"/api/admin/users?q={q}", headers={"X-Telegram-Init-Data": admin_init})
        assert res.status_code == 200
        assert any(it["id"] == target_id for it in res.json()["items"])

    # Admin gifts 7 days to Maria, then gifts another 30 days -> must stack to ~37 days!
    g1 = await client.post(
        "/api/admin/gifts",
        headers={"X-Telegram-Init-Data": admin_init},
        json={"user_id": target_id, "days": 7, "note": "Welcome gift"},
    )
    assert g1.status_code == 200
    exp1 = datetime.fromisoformat(g1.json()["gift"]["applied_expires_at"])

    g2 = await client.post(
        "/api/admin/gifts",
        headers={"X-Telegram-Init-Data": admin_init},
        json={"user_id": target_id, "days": 30},
    )
    assert g2.status_code == 200
    exp2 = datetime.fromisoformat(g2.json()["gift"]["applied_expires_at"])
    assert (exp2 - exp1).total_seconds() >= 29.9 * 86400

    # Real stats: revenue MUST be strictly 50 Stars (gifts NEVER counted as revenue or purchases)
    for period in ("today", "7d", "30d", "all"):
        st = (await client.get(f"/api/admin/stats?period={period}", headers={"X-Telegram-Init-Data": admin_init})).json()
        assert st["users"]["total"] == 3
        assert st["revenue"]["stars_all_time"] == 50
        assert st["subscriptions"]["purchases_total"] == 1
        assert st["subscriptions"]["gifted_total"] == 2
        assert st["subscriptions"]["active"] == 2
        assert st["subscriptions"]["active_gifted"] == 1

    # User detail check
    det = (await client.get(f"/api/admin/users/{target_id}", headers={"X-Telegram-Init-Data": admin_init})).json()
    assert det["subscription"]["active"] is True
    assert det["subscription"]["source"] == "gift"
    assert len(det["gifts_received"]) == 2
    assert len(det["purchases"]) == 0

    # Maria opens app -> receives pending_gift -> claims once -> never shown again!
    boot_after = (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": user_init})).json()
    assert boot_after["limits"]["is_premium"] is True
    assert boot_after["pending_gift"] is not None
    assert boot_after["pending_gift"]["sender_username"] == "adam_admin"

    claim1 = await client.post(
        f"/api/gifts/{boot_after['pending_gift']['id']}/claim",
        headers={"X-Telegram-Init-Data": user_init},
    )
    assert claim1.status_code == 200
    assert claim1.json()["gift"]["claimed_at"] is not None

    # Claim second gift (from the stacked 30d gift)
    boot_mid = (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": user_init})).json()
    if boot_mid["pending_gift"]:
        await client.post(
            f"/api/gifts/{boot_mid['pending_gift']['id']}/claim",
            headers={"X-Telegram-Init-Data": user_init},
        )

    boot_final = (await client.get("/api/bootstrap", headers={"X-Telegram-Init-Data": user_init})).json()
    assert boot_final["pending_gift"] is None

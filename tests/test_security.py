from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from backend.app.config import Settings, get_settings
from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.security import sanitize_https_url


@pytest_asyncio.fixture
async def sec_env():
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

    dev_settings = Settings(
        dev_mode=True,
        allow_test_stars_purchase=True,
        bot_token="",
    )
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_settings] = lambda: dev_settings

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    await engine.dispose()


def test_avatar_url_rejects_xss_schemes():
    assert sanitize_https_url("javascript:alert(1)") is None
    assert sanitize_https_url("data:text/html,<script>alert(1)</script>") is None
    assert sanitize_https_url("http://insecure.example/a.png") is None
    assert sanitize_https_url("https://t.me/i/userpic/320/avatar.jpg") == "https://t.me/i/userpic/320/avatar.jpg"


@pytest.mark.asyncio
async def test_external_forwarded_request_cannot_spoof_dev_user_or_sandbox(sec_env):
    client = sec_env
    # Requests arriving through an external reverse proxy / tunnel include X-Forwarded-For -> MUST be rejected (401)
    r_auth = await client.get(
        "/api/bootstrap",
        headers={"X-Dev-User-Id": "900001", "X-Forwarded-For": "203.0.113.42"},
    )
    assert r_auth.status_code == 401

    # Even with valid local auth, sandbox billing over a forwarded proxy header is blocked (403/401)
    r_sb = await client.post(
        "/api/subscription/test-sandbox",
        headers={"X-Dev-User-Id": "900001", "X-Forwarded-For": "203.0.113.42"},
        json={"action": "activate"},
    )
    assert r_sb.status_code in (401, 403)


@pytest.mark.asyncio
async def test_timezone_hopping_cannot_bypass_daily_swipe_limit(sec_env):
    client = sec_env
    headers_a = {"X-Dev-User-Id": "5050", "X-Timezone-Offset": "180"}
    feed = (await client.get("/api/feed?limit=30", headers=headers_a)).json()
    cards = feed["cards"]

    for i in range(20):
        res = (
            await client.post(
                "/api/feed/swipe",
                headers=headers_a,
                json={"to_material_id": cards[i]["id"], "position_index": i + 1},
            )
        ).json()
        assert res["allowed"] is True

    # Attacker tries flipping timezone to -720 and +840 to escape 20-swipe limit -> MUST stay blocked!
    for spoof_tz in ("-720", "840"):
        r_hop = (
            await client.post(
                "/api/feed/swipe",
                headers={"X-Dev-User-Id": "5050", "X-Timezone-Offset": spoof_tz},
                json={"to_material_id": cards[20]["id"], "position_index": 21},
            )
        ).json()
        assert r_hop["allowed"] is False
        assert r_hop["limit_reached"] is True


@pytest.mark.asyncio
async def test_server_ignores_forged_first_try_hints_and_verifies_two_columns(sec_env):
    client = sec_env
    headers = {"X-Dev-User-Id": "6060"}
    feed = (await client.get("/api/feed?limit=50", headers=headers)).json()
    quiz = next(c for c in feed["cards"] if c["format"] == "standard_quiz")
    two_col = next(c for c in feed["cards"] if c["format"] == "two_columns")

    # Request 2 hints, then try to forge hints_used=0 and first_try=true -> server must award assisted reward (2), NOT 5!
    await client.post("/api/feed/hint", headers=headers, json={"material_id": quiz["id"], "stage": 1})
    await client.post("/api/feed/hint", headers=headers, json={"material_id": quiz["id"], "stage": 2})

    ans = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": quiz["id"], "selected_index": quiz["correct_index"], "hints_used": 0, "first_try": True},
        )
    ).json()
    assert ans["is_correct"] is True
    assert ans["reward"]["oranges_awarded"] == 2  # NOT 5!

    # Forging pairs_completed=true without matched_pairs must fail
    fake_pairs = (
        await client.post(
            "/api/feed/answer",
            headers=headers,
            json={"material_id": two_col["id"], "pairs_completed": True},
        )
    ).json()
    assert fake_pairs["is_correct"] is False


@pytest.mark.asyncio
async def test_security_headers_and_tts_length_cap_and_no_image_quizzes_when_disabled(sec_env):
    client = sec_env
    headers = {"X-Dev-User-Id": "7070"}

    health = await client.get("/api/health")
    assert health.headers.get("x-content-type-options") == "nosniff"
    assert "content-security-policy" in health.headers

    # Oversized TTS payload (>240 chars) must be rejected with 422
    tts_resp = await client.post("/api/tts", headers=headers, json={"text": "a" * 500, "lang": "en"})
    assert tts_resp.status_code == 422

    # Image quiz cards disabled by default until all 16 illustrations are finalized
    feed = (await client.get("/api/feed?limit=60", headers=headers)).json()
    assert all(c["format"] not in ("image_guess_mcq", "image_guess_input") for c in feed["cards"])

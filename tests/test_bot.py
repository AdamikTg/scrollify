from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
import pytest

from bot.bot import WELCOME_TEXT, build_dispatcher


def test_bot_welcome_text_matches_spec():
    assert "Привет! 👋" in WELCOME_TEXT
    assert "Scrollify — приложение, в котором можно изучать языки, просто листая ленту." in WELCOME_TEXT
    assert "Чтобы начать обучение, нажми на кнопку ниже." in WELCOME_TEXT


@pytest.mark.asyncio
async def test_bot_pre_checkout_validation_and_dispatcher():
    dp = build_dispatcher()
    assert dp is not None
    # Verify pre_checkout_query handler rejects wrong amount/currency and accepts 50 XTR
    handlers = dp.pre_checkout_query.handlers
    assert len(handlers) == 1
    cb = handlers[0].callback

    bad_query = MagicMock()
    bad_query.currency = "USD"
    bad_query.total_amount = 50
    bad_query.invoice_payload = "scrollify_premium_30d:123"
    bad_query.answer = AsyncMock()
    await cb(bad_query)
    bad_query.answer.assert_awaited_once()
    assert bad_query.answer.call_args.kwargs["ok"] is False

    good_query = MagicMock()
    good_query.from_user = MagicMock(id=123)
    good_query.currency = "XTR"
    good_query.total_amount = 50
    good_query.invoice_payload = "scrollify_premium_30d:123"
    good_query.answer = AsyncMock()
    await cb(good_query)
    good_query.answer.assert_awaited_once_with(ok=True)

    # Cross-user payload mismatch must be rejected
    spoof_query = MagicMock()
    spoof_query.from_user = MagicMock(id=999)
    spoof_query.currency = "XTR"
    spoof_query.total_amount = 50
    spoof_query.invoice_payload = "scrollify_premium_30d:123"
    spoof_query.answer = AsyncMock()
    await cb(spoof_query)
    assert spoof_query.answer.call_args.kwargs["ok"] is False

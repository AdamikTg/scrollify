from __future__ import annotations

import asyncio
import logging
from datetime import timedelta, timezone

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)
from sqlalchemy import select

from backend.app.config import get_settings
from backend.app.database import async_session_factory, init_db
from backend.app.models import SubscriptionPurchase, User, utcnow
from backend.app.security import TelegramUserPayload, get_or_create_user
from backend.app.services.content_loader import get_content_store
from backend.app.services.limits import get_or_create_subscription

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scrollify.bot")

WELCOME_TEXT = (
    "Привет! 👋\n\n"
    "Scrollify — приложение, в котором можно изучать языки, просто листая ленту.\n\n"
    "Чтобы начать обучение, нажми на кнопку ниже."
)


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    settings = get_settings()

    @dp.message(CommandStart())
    async def cmd_start(message: Message) -> None:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="Открыть Scrollify",
                        web_app=WebAppInfo(url=settings.webapp_url),
                    )
                ]
            ]
        )
        if message.from_user:
            async with async_session_factory() as db:
                await get_or_create_user(
                    db,
                    TelegramUserPayload(
                        telegram_id=message.from_user.id,
                        username=message.from_user.username,
                        first_name=message.from_user.first_name or "Learner",
                        last_name=message.from_user.last_name,
                        avatar_url=None,
                        language_code=message.from_user.language_code,
                    ),
                )
        await message.answer(WELCOME_TEXT, reply_markup=kb)

    @dp.pre_checkout_query()
    async def on_pre_checkout(query: PreCheckoutQuery) -> None:
        sub_cfg = get_content_store().economy.get("subscription", {})
        expected_stars = int(sub_cfg.get("price_stars", 50))
        if query.currency != "XTR" or query.total_amount != expected_stars:
            await query.answer(ok=False, error_message="Неверная сумма или валюта платежа.")
            return
        expected_payload = f"scrollify_premium_30d:{query.from_user.id}" if query.from_user else ""
        if query.invoice_payload != expected_payload:
            await query.answer(ok=False, error_message="Некорректный идентификатор платежа.")
            return
        await query.answer(ok=True)

    @dp.message(F.successful_payment)
    async def on_successful_payment(message: Message) -> None:
        payment = message.successful_payment
        if not payment or not message.from_user:
            return
        sub_cfg = get_content_store().economy.get("subscription", {})
        expected_stars = int(sub_cfg.get("price_stars", 50))
        duration_days = int(sub_cfg.get("duration_days", 30))
        if payment.currency != "XTR" or payment.total_amount < expected_stars:
            logger.warning("Rejected invalid payment payload from %s", message.from_user.id)
            return
        if payment.invoice_payload != f"scrollify_premium_30d:{message.from_user.id}":
            logger.warning("Rejected mismatched invoice_payload from %s", message.from_user.id)
            return

        async with async_session_factory() as db:
            user = await db.scalar(select(User).where(User.telegram_id == message.from_user.id))
            if user is None:
                user = await get_or_create_user(
                    db,
                    TelegramUserPayload(
                        telegram_id=message.from_user.id,
                        username=message.from_user.username,
                        first_name=message.from_user.first_name or "Learner",
                        last_name=message.from_user.last_name,
                        avatar_url=None,
                        language_code=message.from_user.language_code,
                    ),
                )
            sub = await get_or_create_subscription(db, user)
            if sub.telegram_payment_charge_id == payment.telegram_payment_charge_id:
                return  # Idempotent replay guard
            now = utcnow()
            base = now
            if sub.status == "active" and sub.expires_at is not None:
                exp = sub.expires_at if sub.expires_at.tzinfo else sub.expires_at.replace(tzinfo=timezone.utc)
                base = max(exp, now)
            sub.status = "active"
            sub.source = "paid"
            sub.stars_paid = payment.total_amount
            sub.telegram_payment_charge_id = payment.telegram_payment_charge_id
            sub.started_at = sub.started_at or now
            sub.expires_at = base + timedelta(days=duration_days)
            db.add(
                SubscriptionPurchase(
                    user_id=user.id,
                    plan="premium_30d",
                    stars_amount=payment.total_amount,
                    duration_days=duration_days,
                    telegram_payment_charge_id=payment.telegram_payment_charge_id,
                    is_sandbox=False,
                    created_at=now,
                )
            )
            await db.commit()

        await message.answer(
            "Scrollify Premium активирован на 30 дней! Капибара и безлимитная лента уже ждут тебя в приложении."
        )

    return dp


async def main() -> None:
    settings = get_settings()
    if not settings.bot_token:
        logger.warning("BOT_TOKEN is empty. Set BOT_TOKEN in .env to run the Telegram bot.")
        return

    await init_db()
    bot = Bot(token=settings.bot_token)
    dp = build_dispatcher()

    # Configure Telegram Menu Button right next to the message input field
    try:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="Scrollify",
                web_app=WebAppInfo(url=settings.webapp_url),
            )
        )
    except Exception as exc:
        logger.warning("Could not set chat menu button: %s", exc)

    logger.info("Starting Scrollify Telegram Bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

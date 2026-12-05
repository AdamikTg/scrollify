# Scrollify

Современное образовательное **Telegram Mini App**, в котором вместо бесконечного скролла коротких видео пользователь листает адаптивную учебную ленту и изучает иностранный язык вместе с виртуальным питомцем-капибарой.

## Структура проекта

```text
scrollify google/
├── DESIGN.md                  # Главная дизайн-система Scrollify (Web + будущий SwiftUI)
├── README.md                  # Инструкция по запуску и архитектуре
├── requirements.txt           # Зависимости Python
├── Dockerfile                 # Контейнер API + Mini App
├── docker-compose.yml         # PostgreSQL 16 + FastAPI API + Aiogram Bot
├── .env.example               # Шаблон переменных окружения (секреты не хранятся в коде)
├── design-system/             # Аудит конкурентов из Mobbin, anti-slop гайд, токены и промпты
│   ├── competitor-audit.md
│   ├── anti-slop-guide.md
│   ├── tokens.json
│   └── IMAGE_PROMPTS.md       # System Instructions для Google AI Studio (Nano Banana 2.1)
├── assets/                    # Графические ресурсы по категориям
│   ├── brand/                 # Квадратный логотип-матрас сверху (512px / 192px)
│   ├── mascot/                # Каноничная капибара и поза экрана подписки
│   ├── moods/                 # 5 эмоций ежедневного чекина настроения
│   ├── pet/                   # 8 стадий взросления (stages/) и 11 аксессуаров/игрушек (items/)
│   ├── achievements/          # 8 цветных иллюстраций достижений
│   ├── nav/                   # 5 мультяшных иконок плавающего таббара
│   └── cards/                 # 16 тематических иллюстраций для карточек и графа «Кружочки»
├── content/                   # Структурированная учебная база и конфиг экономики
│   ├── economy.json           # Награды апельсинами, лимиты, цены магазина, 8 стадий, достижения
│   ├── ru_en/                 # 115 материалов, 17 узлов карты, 28 вопросов диагностики (RU→EN)
│   └── en_ru/                 # 115 материалов, 18 узлов карты, 28 вопросов диагностики (EN→RU)
├── backend/                   # FastAPI + Async SQLAlchemy (PostgreSQL / локальный SQLite)
│   ├── alembic.ini
│   ├── alembic/env.py
│   └── app/
│       ├── config.py          # Конфигурация из .env
│       ├── database.py        # Подключение asyncpg (PostgreSQL) / aiosqlite (локально)
│       ├── models.py          # ORM-модели пользователей, прогресса, питомца, подписок, наград
│       ├── security.py        # Проверка подлинности Telegram initData (HMAC-SHA256) + Dev-режим
│       ├── main.py            # Точка входа FastAPI + статика Mini App
│       ├── services/          # Адаптивная лента, диагностика, лимиты, экономика, ElevenLabs TTS
│       └── routers/           # REST API (auth, diagnostic, feed, materials, saved, pet, profile)
├── bot/                       # Telegram-бот на Aiogram 3 (/start, кнопка меню, оплата 50 Stars XTR)
│   └── bot.py
├── frontend/                  # Модульный Telegram Mini App (чистый HTML + CSS + ES Modules JS)
│   ├── index.html
│   ├── css/                   # tokens.css, components.css, screens.css
│   └── js/                    # app.js, api.js, audio.js, vfx.js, icons.js, i18n.js, screens/*
├── scripts/                   # Утилиты обработки и оптимизации графики (Pillow flood-fill PNG)
│   └── process_assets.py
└── tests/                     # Автоматические тесты бэкенда и бизнес-логики
    └── test_api.py
```

## Быстрый локальный запуск

1. Установите зависимости:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. (Опционально) Скопируйте `.env.example` в `.env` и укажите `BOT_TOKEN`, `WEBAPP_URL`, `ELEVENLABS_API_KEY` и `DATABASE_URL` (по умолчанию локально используется SQLite `scrollify.db` без установки PostgreSQL).
3. Запустите сервер приложения:
   ```powershell
   python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
   ```
4. Откройте в браузере `http://127.0.0.1:8000` (Dev-режим с эмуляцией Telegram-аккаунта, безопасным тестовым тумблером подписки Stars и синтезом речи браузера).
5. Запуск Telegram-бота (при указанном `BOT_TOKEN` в `.env`):
   ```powershell
   python -m bot.bot
   ```

## Запуск автотестов

```powershell
python -m pytest tests/test_api.py -v
```

## Продакшен-деплой (PostgreSQL + API + Bot)

```bash
cp .env.example .env
# Задайте BOT_TOKEN, WEBAPP_URL (HTTPS), ELEVENLABS_API_KEY, DEV_MODE=false, ALLOW_TEST_STARS_PURCHASE=false
docker compose up -d --build
```

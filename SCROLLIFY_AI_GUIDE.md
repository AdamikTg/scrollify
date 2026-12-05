# Scrollify — Полная техническая инструкция и мастер-промпт для сборки с нуля

> **Назначение документа:** эта инструкция содержит всю архитектуру, дизайн-систему, использованные AI-скиллы, арт-пайплайн, требования безопасности, бизнес-логику, базу данных, а также перечень всех доработок и исправлений, сделанных при создании **Scrollify**. Передайте этот файл любой другой ИИ-модели, чтобы она смогла воспроизвести или доразвить проект с нуля без потери качества и деталей.

---

## 1. Концепция продукта

**Scrollify** — образовательный **Telegram Mini App** для изучения языков в вертикальной полноэкранной ленте (механика TikTok / Instagram Reels) с двумя независимыми направлениями обучения:
- **`ru_en`**: русскоязычный интерфейс → изучение **английского языка** (17 тем, 115 материалов, 28 вопросов диагностики).
- **`en_ru`**: англоязычный интерфейс → изучение **русского языка** (18 тем, включая кириллицу, род и падежи, 115 материалов, 28 вопросов диагностики).

Ключевые продуктовые столпы:
1. **Онбординг и адаптивная диагностика (A1–B2+):** выбор языка, возрастной группы, субъективного уровня → 10 адаптивных вопросов (словарь, грамматика, чтение, аудирование) → первый показ Paywall → ежедневный чек-ин настроения (в лёгком режиме после сложного дня сессия мягко упрощается без потери уровня).
2. **Вертикальная скролл-лента (8 форматов):** `word_intro`, `chat_dialogue`, `sentence_builder`, `two_columns`, `standard_quiz`, `grammar_card`, `word_context` (+ `image_quiz`, который временно скрывается флагом `ENABLE_IMAGE_QUIZ_CARDS=false`, хотя все 16 иллюстраций лежат в `assets/cards/`). Карточки с первых позиций перемежаются по разным форматам.
3. **Радиальная карта знаний «Кружочки»:** 3 концентрических уровня тем вокруг флага изучаемого языка (`US` или `RU`), непрозрачные узлы поверх SVG-связей, нажатие открывает вертикальную под-ленту конкретной темы.
4. **Виртуальный питомец Капибара (Premium) и игровая экономика:** 8 стадий роста за образовательный XP, автоматическое кормление при верных ответах, валюта «Апельсины» 🍊, магазин аксессуаров/игрушек с живой примеркой, инвентарь, поглаживание с 60fps-анимацией лапок.
5. **Оплата Telegram Stars (50 ⭐ за 30 дней):** разовая оплата без скрытого автопродления; после истечения срока данные, сохранения и питомец не удаляются.
6. **Административная панель + система дарения подписок:** доступ строго по подтверждённому на сервере `Telegram ID` администратора (`7842359858`), живая аналитика из БД, управление пользователями, дарение Premium с суммированием срока и полноэкранной анимацией получения подарка.

---

## 2. Использованные скиллы и правила, которыми нужно руководствоваться

При создании и полировке проекта использовались следующие специализированные скиллы (подключите их в окружении новой ИИ):

| Скилл | Установка / Источник | Что именно применять в Scrollify |
| :--- | :--- | :--- |
| **`apple-design`** | `npx skills add https://github.com/emilkowalski/skills --skill apple-design` | Плавные пружины (`cubic-bezier(0.22, 1, 0.36, 1)`), шторки Bottom Sheet с 1:1 drag-to-dismiss и резиновым перетягиванием вверх, плавающая капсула навигации (в стиле Muse) со скользящей пилюлей `.muse-tab-slider`, отказ от жёстких скачков при смене темы/языка, табличные цифры (`font-variant-numeric: tabular-nums`), поддержка `prefers-reduced-motion` и переключателя в настройках. |
| **`improve-animations`** | `npx skills add https://github.com/emilkowalski/skills --skill improve-animations` | Композитные GPU-анимации (`transform`, `opacity`), прерываемость свайпов и драга, FLIP-перелёт плашек в `sentence_builder` (с 3D-кромкой в духе Duolingo, но строго в палитре Scrollify `#557DB5`/`#F5F8FC`), отсутствие лишних прыжков на утилитарных переключателях. |
| **`security-audit`** | Cloudflare `security-audit` skill | Обязательный аудит всех эндпоинтов: fail-closed `DEV_MODE=false` по умолчанию, блокировка заголовков прокси для локального dev-входа, защита от накрутки лимитов часовым поясом, серверный подсчёт попыток и подсказок, атомарное списание валюты в SQL, строгий `BOT_TOKEN` HMAC-SHA256, проверка платежей Stars и серверный RBAC админки (`require_admin`). |
| **Remotion + FFmpeg** | `https://www.remotion.dev/get-started.md` + `FFmpeg` | Создание отдельной студии `video-studio/` (Remotion v4 TypeScript) для 60fps промо-ролика (`scrollify-intro.mp4` 1080×1920), цикла питомца (`capybara-pet.mp4` 600×600) и **скелетной 2D-анимации подъёма лапок** (`CapybaraWaveRig` → `capybara-wave.mp4` + прозрачный 512×512 WebP `assets/pet/anim/capy_wave_stage12.webp`). |
| **Mobbin Design Research** | `mobbin` (`best-practices`, `search`, `redesign-screen`) | Разбор реальных экранов конкурентов (`Duolingo`, `Opal`, `Muse`, `Drops`, `Memrise`, `Finch`, `Headspace`, `Apple Health`). Результаты зафиксированы в `design-system/competitor-audit.md` и `design-system/anti-slop-guide.md`. |
| **`ui-ux-pro-max` / `frontend-design`** | Локальные UI/UX-скиллы | Анти-AI-slop правила: никакого фиолетового неона, лишних теней или каши из градиентов. Светлая тема: `#F5F8FC` (Porcelain Canvas) + `#FFFFFF` + Cobalt `#557DB5` + Yuzu `#FF9F43`. Тёмная тема: `#000000` / `#14181F` + светло-кобальтовый акцент. Единая пара шрифтов `Inter` + `Plus Jakarta Sans`. |

---

## 3. Структура проекта (чистый корень без мусора)

```text
scrollify/
├── DESIGN.md                      # Мастер-дизайн-система (17 разделов, переносима на SwiftUI)
├── SCROLLIFY_AI_GUIDE.md          # Этот документ-инструкция для сборки с нуля
├── README.md                      # Документация по запуску (Docker, local, Telegram)
├── requirements.txt               # Зависимости Python (FastAPI, SQLAlchemy, Aiogram, Pillow, pytest...)
├── Dockerfile & docker-compose.yml# Контейнеризация backend + postgres + bot
├── .env.example / .env            # Секреты (BOT_TOKEN, ADMIN_TELEGRAM_IDS, DEV_MODE...)
│
├── design-system/
│   ├── tokens.json                # JSON-токены цветов, отступов, радиусов и анимаций
│   ├── competitor-audit.md        # Анализ Duolingo, Opal, Muse, Drops, Finch, Apple Health
│   ├── anti-slop-guide.md         # Строгие ограничения против шаблонного «AI-дизайна»
│   └── IMAGE_PROMPTS.md           # Промпты для Google AI Studio (Nano Banana 2.1, 4K, 1:1)
│
├── assets/
│   ├── brand/                     # logo_app_icon.png (512), logo_app_icon_192.png, brandkit_board.png
│   ├── mascot/                    # capybara_master.png, capybara_paywall.png, capybara_sad_limit.png
│   ├── moods/                     # ideal.png, good.png, tired.png, angry.png, bad.png
│   ├── pet/
│   │   ├── stages/                # stage_1.png .. stage_8.png
│   │   ├── items/                 # 11 аксессуаров и игрушек + orange_currency.png
│   │   └── anim/                  # capy_wave_stage12.webp (прозрачный WebP из Remotion)
│   ├── achievements/              # 8 иллюстраций достижений
│   ├── nav/                       # 5 мультяшных иконок таб-бара (tab_feed..tab_profile)
│   ├── cards/                     # 16 образовательных иллюстраций тем/слов
│   └── videos/                    # Готовые MP4 из Remotion (scrollify-intro, capybara-pet, capybara-wave)
│
├── content/
│   ├── economy.json               # Стадии питомца, anchor-координаты аксессуаров, цены, награды, достижения
│   ├── ru_en/                     # topics.json (17), materials.json (115), diagnostic.json (28)
│   └── en_ru/                     # topics.json (18), materials.json (115), diagnostic.json (28)
│
├── backend/app/
│   ├── config.py                  # Settings (DEV_MODE=false default, ADMIN_TELEGRAM_IDS=7842359858)
│   ├── database.py                # Async SQLAlchemy + init_db() с безопасной миграцией колонок
│   ├── models.py                  # Все 14 таблиц БД (включая SubscriptionPurchase и SubscriptionGift)
│   ├── security.py                # HMAC-SHA256 initData, is_local_loopback, require_admin, sanitize_https_url
│   ├── main.py                    # FastAPI app, CSP/CORS middleware, статика /assets и /static
│   ├── services/
│   │   ├── content_loader.py      # Кэшированный загрузчик content/*.json
│   │   ├── adaptive.py            # Диагностика, чередование форматов ленты, расчёт карты тем
│   │   ├── economy.py             # XP, апельсины, 8 стадий, эмоции, достижения, атомарный магазин
│   │   ├── limits.py              # Локальная полночь по timezone, 20 свайпов/20 сохранений Free, Premium check
│   │   ├── gifts.py               # Дарение подписок (расширяемый gift_type: admin_gift / user_gift), суммирование срока
│   │   └── tts.py                 # Кэшированный ElevenLabs TTS с фолбэком на Web Speech API
│   └── routers/
│       ├── auth.py                # /api/bootstrap (включая is_admin и pending_gift), onboarding, mood
│       ├── diagnostic.py          # Адаптивные вопросы и итоговый маршрут
│       ├── feed.py                # Лента, свайпы, 3-этапные подсказки, проверка ответов
│       ├── materials.py           # Радиальная карта тем + сохранённое
│       ├── pet.py                 # Питомец, кормление, тап, магазин, экипировка
│       ├── profile.py             # Профиль (is_admin), настройки, тест-биллинг, Stars invoice, удаление, TTS
│       ├── gifts.py               # /api/gifts/pending и /api/gifts/{id}/claim
│       └── admin.py               # /api/admin/{me,stats,users,users/{id},gifts} строго за require_admin
│
├── bot/bot.py                     # Aiogram 3 бот: /start, кнопка WebApp, MenuButton, XTR Stars чеки + SubscriptionPurchase
├── frontend/
│   ├── index.html                 # Оболочка, splash, flow-root, app-shell, плавающий таб-бар Muse, модалки
│   ├── css/                       # tokens.css, components.css, screens.css
│   └── js/
│       ├── api.js                 # Fetch wrapper, Telegram initData header, haptic, openTelegramInvoice
│       ├── i18n.js                # Полный словарь RU и EN
│       ├── icons.js               # Безопасные SVG-фолбэки + иконки табов и действий карточки
│       ├── audio.js               # TTS проигрыватель с усилением громкости Web Audio GainNode ×1.65
│       ├── vfx.js                 # Салют + волна ответа, тосты, showSadErrorState
│       ├── giftModal.js           # Полноэкранная анимация получения подаренной подписки (в стиле Opal)
│       ├── app.js                 # Жизненный цикл boot(), проверка pending_gift, переключение вкладок, тема
│       └── screens/               # onboarding.js, feed.js, materials.js, pet.js, saved.js, profile.js, admin.js
│
├── scripts/
│   ├── process_assets.py          # Извлечение листов + BFS-удаление белого фона и ореолов (de-matting)
│   ├── build_capy_rig.py          # Сборка 2D-рига капибары (body.png с бесшовным животом)
│   ├── retouch_sad_capybara.py    # Добавление аккуратной слезинки к грустной капибаре
│   └── deploy_gh_pages.py         # Сборка и публикация фронтенда + ассетов на GitHub Pages (gh API)
│
├── tests/                         # pytest: test_api.py, test_bot.py, test_security.py, test_admin_gifts.py
└── video-studio/                  # Студия Remotion v4 (ScrollifyIntro, CapybaraPetAnim, CapybaraWaveRig)
```

---

## 4. Арт-пайплайн и анимация капибары

1. **Единый стиль (Google AI Studio — Nano Banana 2.1, 4K, 1:1):**
   - Обязательно прикреплять `capybara_master.png` как референс. Тёплая коричная шерсть (`#D58A52`), кремовый живот (`#F8DCB6`), мягкие коричневые контуры (`#98572E` — никогда не чисто чёрный `#000000`), светло-персиковые блики, тёмные глаза-бусинки без белых склер.
   - **Важный урок:** для маскота генерируйте **1 позу = 1 отдельный 1:1 кадр** (не сетку 4×2), иначе падает чёткость и появляются искажения по краям.
   - Для вырезания фона (`scripts/process_assets.py`): сначала BFS flood-fill снаружи по белому порогу, затем color de-matting по граничным пикселям (`remove_white_bg_clean`), чтобы на **тёмной теме (`#000000`)** не оставалось белого ореола.
2. **Грустная поза для лимитов и ошибок (`assets/mascot/capybara_sad_limit.png`):**
   - Используется в модальном окне дневного лимита (20 свайпов / 20 сохранений), при пустой ленте и на экранах ошибок (`showSadErrorState` в `vfx.js`).
   - Имеет грустный взгляд вниз, нахмуренную бровку и аккуратную слезинку под глазом (сделанную в `scripts/retouch_sad_capybara.py`).
3. **Анимация подъёма лапок через Remotion (без склеек и мерцания):**
   - `scripts/build_capy_rig.py` подготавливает чистое тело `body.png` без следов лапок и теней на животе.
   - В `video-studio/src/compositions/CapybaraWaveRig.tsx` обе лапки рисуются **чистыми математическими SVG-кривыми Безье** в точной палитре `stage_2.png` (`#D58A52`, `#98572E`, `#EFBE8D`) с круглыми плечами (чтобы при повороте не было ни единого рваного пикселя) и плавным кроссфейдом с `stage_2.png` на первых/последних 5 кадрах.
   - На фронтенде (`pet.js` + `screens.css`) используется **двухслойный оверлей** (`.capy-base-img` + `.capy-wave-overlay` поверх с предварительным `decode()`): `src` базовой картинки никогда не меняется, поэтому после окончания анимации **полностью отсутствует мерцание**.

4. **Иконки «Магазин» и «Хранилище» в стиле Tab Bar:**
   - Без тёмных обводок (`border-top-color` убран с `.pet-side-btn`, фон/границы повторяют `.muse-tabbar`), мягкие двухтонные плоские формы в цветах `tab_feed` и `tab_saved`.

---

## 5. Ключевые UX/UI-решения и исправленные проблемы

Во время разработки был выявлен и исправлен ряд критичных деталей, которые обязательно нужно сохранить при сборке с нуля:

1. **Плавающий таб-бар в стиле Muse без белой полосы и со скольжением:**
   - В `components.css` у `.muse-tabbar` убрана жёсткая белая верхняя граница (заменена на переменную `--tabbar-border`, корректную в Dark Theme).
   - Под кнопками добавлен единый индикатор `.muse-tab-slider` (`moveTabSlider(tab)` в `app.js`), который плавно перекатывается между вкладками по `offsetLeft` и `offsetWidth` через `translate3d(...)` и пружинный тайминг.
2. **Нулевое дёрганье при смене темы, языка и вкладок:**
   - При смене темы (`light`/`dark`), TTS или Reduced Motion в `profile.js` обновление происходит **на месте (`inPlace: true`)** с мягким классом `.theme-transitioning` без перерисовки DOM.
   - При смене языка (`RU ↔ EN`) запоминается `scrollTop` контейнера `.scroll-screen` (`preserveScroll: true`), а при переключении вкладок нет промежуточного «мигания».
3. **Вертикальный свайп ленты:**
   - На `.feed-viewport` обязательно `overflow: clip;` (не `hidden`, чтобы не сбивать snap/scroll), а свайп вниз к следующей карточке работает корректно (порог вертикального перетаскивания > 14px позволяет начинать свайп даже с области кнопок ответа!).
   - `adaptive.py` принудительно чередует все 6 активных форматов с первых же карточек (`word_intro → chat_dialogue → sentence_builder → two_columns → standard_quiz → grammar_card`) и отдаёт по 95 карточек.
4. **Непрозрачные кружочки на карте «Кружочки»:**
   - SVG-линии связей лежат на `z-index: 1`, а узлы тем на `z-index: 2` со **100% непрозрачной заливкой** в обеих темах, чтобы линии не просвечивали внутри кружков. В центре — флаг изучаемого языка.
5. **Озвучка (TTS):**
   - В `audio.js` выставлена громкость `1.0` для Web Speech и усиление через Web Audio API `GainNode (×1.65)` с лимитером для MP3-файлов.
6. **Конструктор предложений (`sentence_builder`):**
   - Тактильные плашки с нижней 3D-кромкой в стиле Duolingo, FLIP-анимация перелёта слова из банка в строку ответа и обратно, цветовая строгость Opal.
7. **Профиль и достижения:**
   - На главном экране профиля показываются 2 лучших достижения + кнопка «Посмотреть ещё (8)», открывающая отдельную страницу всех 8 наград; рядом со статусом Premium нет лишней галочки.
8. **Оплата в браузере vs Telegram:**
   - Кнопка покупки проверяет `Boolean(window.Telegram?.WebApp?.initData)`. Внутри реального Telegram вызывается `openTelegramInvoice`, а на локальном `127.0.0.1` в dev-режиме срабатывает sandbox-покупка.

---

## 6. Требования безопасности (по итогам Cloudflare `security-audit`)

При реализации с нуля **обязательно** соблюсти все 7 закрытых уязвимостей (покрыты `tests/test_security.py` и `tests/test_admin_gifts.py`):

1. **Fail-closed авторизация:** `DEV_MODE=False` и `ALLOW_TEST_STARS_PURCHASE=False` по умолчанию. Заголовок `X-Dev-User-Id` разрешается только при `DEV_MODE=True` И прямом локальном подключении (`is_local_loopback` отклоняет любой запрос с заголовками `X-Forwarded-For`, `X-Real-IP` или `Forwarded`). Внешние пользователи через туннель обязаны передавать валидный HMAC-SHA256 `X-Telegram-Init-Data`.
2. **Запрет бесплатного Premium через sandbox:** `/api/subscription/test-sandbox` требует одновременно `ALLOW_TEST_STARS_PURCHASE=True` и `is_local_loopback`.
3. **Защита от накрутки лимита часовым поясом:** заголовок `X-Timezone-Offset` можно обновить не чаще 1 раза в 24 часа (`User.timezone_updated_at`).
4. **Серверная проверка прогресса:** сервер сам берёт `attempts_count` и `hints_used_total` из `MaterialProgress` и проверяет пары `matched_pairs` в `two_columns` (клиентские флаги игнорируются).
5. **Валидация Telegram Stars в `bot/bot.py`:** проверка точного `invoice_payload == f"scrollify_premium_30d:{tg_id}"`, `currency == "XTR"`, `total_amount == 50` и идемпотентности по `telegram_payment_charge_id`. Настоящая покупка фиксируется в `SubscriptionPurchase(is_sandbox=False)`.
6. **Атомарный магазин питомца:** списание апельсинов идёт одним условным SQL-запросом `UPDATE users SET oranges_balance = oranges_balance - price WHERE id = :uid AND oranges_balance >= price`.
7. **Санитизация и заголовки:** `avatar_url` пропускает только `https://`; `/api/tts` ограничен `240` символами и rate-limit `30 req/min`; настроены CSP, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy` и строгий CORS (`allow_credentials=False`).
8. **Серверный RBAC админки:** все маршруты `/api/admin/*` защищены зависимостью `require_admin`, которая сверяет **подтверждённый сервером `user.telegram_id`** с `ADMIN_TELEGRAM_IDS` (`7842359858`). Даже если кто-то подменит UI, API вернёт `403 Forbidden`.

---

## 7. Административная панель, аналитика, подарки и архитектура на вырост

### 7.1 Доступ и скрытие
- В `config.py` задано `admin_telegram_ids: str = "7842359858"`.
- Сервер вычисляет `is_admin = telegram_id in admin_id_set` и передаёт в `/api/bootstrap` и `/api/profile`.
- В `profile.js` кнопка **«🛡 Админ-панель»** рендерится **только при `u.is_admin === true`**. Для всех остальных она физически отсутствует в DOM.

### 7.2 Реальная аналитика из БД (`/api/admin/stats?period=today|7d|30d|all`)
Все метрики вычисляются напрямую из таблиц `users`, `daily_usage`, `subscriptions`, `subscription_purchases`, `subscription_gifts`, `material_progress`, `diagnostic_results`:
- Пользователи: всего, новые регистрации, активные **DAU / WAU / MAU**, бесплатные сейчас.
- Подписки и монетизация: активные (разбивка `paid` vs `gift`), завершившиеся, подаренные (за период и всего), реальные покупки, конверсия Free → Paid (%), **общий доход в Telegram Stars ⭐** (строго по `SubscriptionPurchase` с `is_sandbox=False` — подаренные подписки и sandbox-тесты **НЕ** попадают в покупки и доход!).
- Обучение: среднее число свайпов и выполненных заданий на активного пользователя, процент правильных ответов, популярные темы обучения (топ-8), распределение по языкам и уровням знаний (`A1`, `A2`, `B1`, `B2+`).
- Удержание: когортный Retention **D1 / D7 / D30**.
- Визуализация (`admin.js`): SVG-графики активности и регистраций по дням, кольцевые SVG-диаграммы языков/уровней, прогресс-бары тем и карточки метрик с поддержкой светлой и тёмной тем.

### 7.3 Управление пользователями и дарение подписки (`/api/admin/users`, `/api/admin/gifts`)
- Поиск по **Telegram ID**, **`@username`** и **7-значному Scrollify ID**.
- Детальная карточка пользователя: даты регистрации и последней активности, прогресс по языку и уровню, точность, серия, статус подписки, история покупок, история полученных подарков, значки достижений, стадия питомца (`1–8`) и баланс апельсинов 🍊.
- **Дарение подписки:** выбор `7`, `30`, `90` или **произвольного количества дней (`1..3650`)** + комментарий.
- **Суммирование срока (`backend/app/services/gifts.py`):** если у получателя подписка уже активна (`expires_at > now`), дни прибавляются поверх оставшегося срока (`base = max(expires_at, now) + timedelta(days)`).
- **Расширяемость под подарки между пользователями:** модель `SubscriptionGift` и хук `can_send_gift(sender)` сразу спроектированы под `gift_type="admin_gift"` (сейчас) и `gift_type="user_gift"` + `stars_paid_by_sender` (в будущем, когда пользователь сможет купить подарок другу за Stars — тогда продажа подарка попадёт в `SubscriptionPurchase`, не ломая учёт бесплатных админских подарков).

### 7.4 Полноэкранная анимация получения подарка (`frontend/js/giftModal.js`)
- При каждом запуске приложения (`/api/bootstrap`) сервер проверяет `SubscriptionGift` с `claimed_at IS NULL`.
- При наличии неполученного подарка вместо обычного входа включается полноэкранный экран в эстетике **Opal + Scrollify**:
  1. Пульсирующие мягкие кольца ауры и появление капибары с подарочной коробкой Scrollify (`#557DB5` + золотая лента `#FF9F43`).
  2. Лёгкое дрожание коробки → крышка плавно открывается, из коробки поднимается золотой луч и разлетаются искры.
  3. Плавный fade-in текста: **«Вам подарили Scrollify Premium!»**, ниже **«Подарок от @username»**, чип со сроком («На X дней») и кнопка **«Получить подарок»**.
  4. Нажатие вызывает `POST /api/gifts/{id}/claim` → выставляет `claimed_at = now()`, запускает салют частиц и закрывает экран навсегда (повторно больше не показывается).

---

## 8. Запуск, тестирование и особенности Windows

1. **Переменные окружения (`.env`):**
   - Обязательны `BOT_TOKEN`, `WEBAPP_URL` (актуальный HTTPS-туннель/домен для Telegram), `ADMIN_TELEGRAM_IDS=7842359858`.
   - Для локальной разработки: `DEV_MODE=true`, `ALLOW_TEST_STARS_PURCHASE=true`. Для продакшена в `docker-compose.yml`: оба `false` и PostgreSQL `DATABASE_URL`.
2. **Локальный запуск:**
   ```powershell
   python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
   python -m bot.bot
   ```
   *(На Windows команды `npm`/`npx` вызывать как `npm.cmd`/`npx.cmd`, а перед крупными правками делать zip-бэкап в `backups/`, исключая `node_modules` и `__pycache__`.)*
3. **Автотесты (`pytest`):**
   ```powershell
   python -m pytest tests -o asyncio_default_fixture_loop_scope=function -v
   ```
   Перед релизом обязательно проверить:
   - API и экономику (`test_api.py`),
   - бота и Telegram Stars (`test_bot.py`),
   - безопасность (`test_security.py`),
   - RBAC админ-панели (`403` для не-админа, `200` для `7842359858`), расчёт реальной аналитики без учёта подарков в доходе, суммирование подаренных дней и однократный показ подарка (`test_admin_gifts.py`),
   - визуальную проверку всех экранов и анимаций в реальном мобильном вьюпорте `390×844` (0 ошибок в консоли и 0 битых картинок).

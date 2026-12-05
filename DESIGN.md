# Scrollify — Master Design System Specification (`DESIGN.md`)

> **Version:** 1.0.0  
> **Platforms:** Telegram Mini App (HTML / CSS / Vanilla JS) -> Future Native iOS (Swift / SwiftUI)  
> **Single Source of Truth:** All color, typography, spacing, radius, and motion values in code MUST reference [`design-system/tokens.json`](./design-system/tokens.json) and CSS custom properties (`--sc-*`) — never arbitrary per-screen magic numbers.  
> **Competitive & Anti-Slop Research:** See [`design-system/competitor-audit.md`](./design-system/competitor-audit.md) and [`design-system/anti-slop-guide.md`](./design-system/anti-slop-guide.md).  
> **Asset Generation Bible:** See [`design-system/IMAGE_PROMPTS.md`](./design-system/IMAGE_PROMPTS.md).

---

## 1. Visual Philosophy & Guardrails

Scrollify replaces mindless vertical scrolling with calm, rewarding language micro-learning. Its visual identity blends:
- **Apple native calm & Brilliant focus** (single `1px`-bordered shadow-free exercise cards, 1-accent-per-zone restraint, plain-text secondary actions like `Skip`/`Reset`, fluid gesture physics).
- **Muse floating navigation** (floating full-capsule frosted pill bar with low-chroma active capsule).
- **Opal, Finch & Headspace restraint** (pure `#000000` OLED dark mode, bounded `~38%` pet stage with matte pastel sheets, `80%+` negative space on mood check-ins, zero `"BEST VALUE"` paywall starbursts).
- **Duolingo warmth** (expressive original Capybara mascot, chunky colorful flat-vector cartoon tab icons, unmistakable celebration feedback).

**Non-Negotiable Brand Rules:**
1. **Black text in Light Mode:** All headings, vocabulary words, task prompts, answers, and body copy use pure `#000000`. **Never paint text blue** — `#557DB5` is strictly reserved for buttons, active indicators, and interactive icons.
2. **White primary buttons in Dark Mode:** Dark theme uses pure `#000000` background, `#FFFFFF` primary text, and crisp `#FFFFFF` primary buttons with high-contrast `#000000` text.
3. **Zero AI-Slop:** No purple/indigo startup gradients, no heavy grey drop-shadow soup, no 3-layer box nesting, no emojis standing in for illustrations or achievements, no artificial splash timers.
4. **Native Mobile Proportions:** Never shrink a desktop webpage into a phone viewport. Every interactive target is at least `44×44px` with `>= 8px` gap between adjacent controls.

---

## 2. Color Palette (Light & Dark Themes)

### 2.1 Brand Accent Tokens
| Token | CSS Variable | Value | Usage |
| :--- | :--- | :--- | :--- |
| Brand Primary | `--sc-accent` | `#557DB5` | Primary buttons (light), card action icons, active indicators, map available borders, logo water |
| Brand Hover | `--sc-accent-hover` | `#466CA3` | Hover / pointer emphasis on primary buttons |
| Brand Pressed | `--sc-accent-pressed` | `#3B5D8F` | Active pointer-down state |
| Brand Soft (Light) | `--sc-accent-soft` | `rgba(85, 125, 181, 0.12)` | Selected option fill, active tab rounded-square frame, subtle pills |
| Brand Soft (Dark) | `--sc-accent-soft` (dark) | `rgba(85, 125, 181, 0.22)` | Active tab frame & selected option fill on dark surfaces |
| Brand Border Tint | `--sc-accent-border` | `rgba(85, 125, 181, 0.35)` | Active tab frame stroke, focus outlines, subtle badges |
| Water Ripple | `--sc-water-ripple` | `#BCE1FA` | Logo wave arcs, splash accents |

### 2.2 Theme Surface & Ink Tokens
| Role | CSS Variable | Light Theme (`[data-theme="light"]`) | Dark Theme (`[data-theme="dark"]`) |
| :--- | :--- | :--- | :--- |
| App Canvas | `--sc-bg` | `#F5F8FC` | `#000000` |
| Primary Surface (Cards) | `--sc-surface` | `#FFFFFF` | `#121417` |
| Subtle / Elevated Surface | `--sc-surface-subtle` | `#EDF3FA` | `#1B1F26` |
| Translucent Chrome (Tab Bar) | `--sc-chrome` | `rgba(255, 255, 255, 0.90)` | `rgba(22, 24, 29, 0.90)` |
| Active Tab Inner Capsule | `--sc-tab-active` | `rgba(85, 125, 181, 0.12)` | `rgba(255, 255, 255, 0.12)` |
| Wardrobe / Detail Sheet Bg | `--sc-sheet-matte` | `#F3F4F6` (or `#F5F8FC`) | `#121417` |
| Primary Text & Headings | `--sc-text` | `#000000` | `#FFFFFF` |
| Secondary Text | `--sc-text-secondary` | `#5A6577` | `#9AA4B2` |
| Muted / Disabled Text | `--sc-text-muted` | `#8793A6` | `#6B7482` |
| Hairline Border (`1px`) | `--sc-border` | `rgba(0, 0, 0, 0.08)` | `rgba(255, 255, 255, 0.11)` |
| Strong Border | `--sc-border-strong` | `rgba(0, 0, 0, 0.16)` | `rgba(255, 255, 255, 0.22)` |
| Primary Button Bg | `--sc-btn-primary-bg` | `#557DB5` | `#FFFFFF` |
| Primary Button Ink | `--sc-btn-primary-text` | `#FFFFFF` | `#000000` |
| Secondary Button Bg | `--sc-btn-secondary-bg` | `#EDF3FA` | `#1B1F26` |
| Secondary Button Ink | `--sc-btn-secondary-text` | `#000000` | `#FFFFFF` |
| Modal Scrim | `--sc-scrim` | `rgba(15, 23, 36, 0.42)` | `rgba(0, 0, 0, 0.68)` |

### 2.3 Semantic & Mascot Palette
| Role | Token | Value (Light Soft / Dark Soft) | Usage |
| :--- | :--- | :--- | :--- |
| Success | `--sc-success` | `#2EA043` (`#E6F7EA` / `rgba(46,160,67,0.18)`) | Correct answers, completed map circles, scalloped success wave |
| Error | `--sc-error` | `#D94646` (`#FDECEC` / `rgba(217,70,70,0.18)`) | Wrong choice indicator, destructive account deletion, error banner |
| Warning / Oranges | `--sc-orange` | `#F08A24` (`#FFF3E3` / `rgba(240,138,36,0.18)`) | Oranges currency, celebration sparks, streak highlight |
| Review Amber | `--sc-review` | `#E59A24` (`#FFF6E5` / `rgba(229,154,36,0.20)`) | Map nodes in `needs_review` state |
| Capybara Fur Primary | `--sc-capy-fur` | `#C68B59` | Warm caramel body/head fill |
| Capybara Fur Shadow | `--sc-capy-shadow` | `#A36A3E` | Chestnut shadows, soft contours, inner ear, toe ticks |
| Capybara Snout/Belly | `--sc-capy-cream` | `#F5E2CC` | Cream muzzle oval and belly patch |
| Capybara Eyes/Nose | `--sc-capy-ink` | `#2B1E17` | Warm espresso eyes, nose bean, smile (never `#000000`) |
| Capybara Blush | `--sc-capy-blush` | `#F2A490` | Soft peach oval cheeks |
| Capybara Highlight | `--sc-capy-highlight` | `#E2B486` | Rounded specular pill sheen on brow and back |

---

## 3. Typography & Legal SF Pro Display Web Strategy

### 3.1 Legal Usage of SF Pro Display on the Web (Telegram Mini App)
- **Licensing Constraint:** Apple's SF Pro Display license restricts redistribution and forbids self-hosting `.ttf`/`.otf`/`.woff2` files on web servers for third-party web apps.
- **Compliant Production Solution:** Never host Apple font binaries in the repository. Instead, declare the native system font stack for headings:
  ```css
  --sc-font-display: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Plus Jakarta Sans", "Inter", sans-serif;
  --sc-font-body: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
  ```
  - On **iOS & macOS Telegram WebViews** (the primary Apple audience), `-apple-system` / `BlinkMacSystemFont` **legally invokes native system SF Pro Display** with zero license violation and zero extra font download.
  - On **Android, Windows & Linux**, Google Fonts / self-hosted open-source **Plus Jakarta Sans Regular 400** (for headings, sharing SF Pro Display's calm circular apertures and clean neo-grotesque geometry) and **Inter Regular 400** (for body & small UI, full Cyrillic + Latin support) render seamlessly.

### 3.2 Lowercase Brand Wordmark (`scrollify`)
- **Text:** `scrollify` (strictly lowercase).
- **Font:** `Inter Regular 400` (`font-weight: 400`).
- **Tracking:** `-0.03em`.
- **Color:** `#000000` on light splash/surfaces, `#FFFFFF` on `#557DB5` brand splash or `#000000` dark surfaces.
- **Clear Space:** Minimum `0.5×` x-height around all edges; never stretch, italicize, outline, or apply gradient fills.

### 3.3 Type Scale, Optical Tracking & Numerals
Following Apple WWDC *The Details of UI Typography*, tracking tightens as size increases and relaxes slightly on small UI text. All counts, IDs, percentages, XP values, and Orange balances enforce `font-variant-numeric: tabular-nums`.

| Token | Font Family | Weight | Size | Line Height | Tracking | Role |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `wordHero` | `--sc-font-display` | `400` | `clamp(32px, 9.5vw, 42px)` | `1.08` | `-0.025em` | Target-language word on Word Intro card |
| `h1` | `--sc-font-display` | `400` | `28px` | `1.16` | `-0.02em` | Screen titles, onboarding prompts, paywall hero title |
| `h2` | `--sc-font-display` | `400` | `22px` | `1.22` | `-0.015em` | Task prompt headers, section titles, sheet headers, pet name |
| `h3` | `--sc-font-display` | `400` | `18px` | `1.28` | `-0.01em` | Blurred translation reveal, card subheaders, grouped list titles |
| `bodyLg` | `--sc-font-body` | `400` | `17px` | `1.45` | `0em` | Primary buttons, answer options, dialogue messages |
| `body` | `--sc-font-body` | `400` | `15px` | `1.48` | `0em` | Explanations, 3-stage hints, grammar notes, settings rows |
| `caption` | `--sc-font-body` | `400` | `13px` | `1.38` | `+0.005em` | Level sub-descriptions, save counts, progress labels |
| `tabLabel` | `--sc-font-body` | `400` | `10.5px` | `1.20` | `+0.01em` | Single-word label under cartoon tab icons in Muse floating capsule |
| `micro` | `--sc-font-body` | `400` | `11px` | `1.25` | `+0.01em` | Radial map node captions, compact badges, micro metadata |

> **Hierarchy Without Heavy Bold Abuse:** Keep headings at `400` Regular per brief (`SF Pro Display Regular 400` / `Inter Regular 400`), establishing unmistakable visual hierarchy through generous size contrast, negative display tracking, breathing room, and pure black/white vs muted slate ink separation. Reserve `500–600` exclusively for high-impact celebration sticker bursts (`PERFECT` / `ОТЛИЧНО!`) or active pill contrast if needed for WCAG AA legibility.

---

## 4. Spacing, Radii, Elevation & Safe Areas

- **Base Grid:** `4px` (`4, 8, 12, 16, 20, 24, 32, 40, 48`).
- **Screen Horizontal Padding:** `16px` (`--sc-space-4`) on standard screens; `20px` inner card padding (`--sc-space-5`).
- **Stacked Option Gap:** `12px` (`--sc-space-3`, Drops-inspired rhythmic clarity).
- **Border Radii:**
  - `--sc-radius-sm`: `10px` (word-bank chips, inline badges, recessed slots)
  - `--sc-radius-md`: `14px` (text inputs, compact tiles, active tab rounded-square frame)
  - `--sc-radius-lg`: `16px` (primary buttons, option cards, settings groups, achievement tiles)
  - `--sc-radius-xl`: `20px` (educational task containers, paywall benefit card)
  - `--sc-radius-2xl`: `24px` (bottom sheets, modal cards, scalloped feedback sheet top corners)
  - `--sc-radius-pill`: `9999px` (circular avatars, topic map nodes, pill tags)
- **Elevation Discipline (Brilliant & Finch Rule):** Max 2 nested layers (`canvas -> card`). Exercise cards are single `1px`-bordered shadow-free panels (`1px solid var(--sc-border)`), reserving gentle ambient shadow strictly for floating overlays (`0 4px 16px rgba(0,0,0,0.06)` on the Muse floating tab bar).
- **Telegram Mini App Safe Areas:**
  - Full-height shell binds to `height: var(--tg-viewport-stable-height, 100dvh)`.
  - Top padding respects `env(safe-area-inset-top, 0px)` + Telegram Mini App top chrome inset (`--tg-content-safe-area-inset-top, 0px`).
  - Bottom clearance above the floating Muse capsule accounts for `64px` bar height + `14px` bottom float + `env(safe-area-inset-bottom, 0px)` (`calc(94px + env(safe-area-inset-bottom, 0px))` for scrollable lists).

---

## 5. Buttons & Interactive States

All primary mobile buttons are full-width (inside `16px` horizontal padding), `52px` tall (`min-height: 48px`), `16px` rounded (`--sc-radius-lg`), single-line centered `17px` (`bodyLg`), with instant `pointerdown` scale compression (`scale(0.97)` in `90ms`).

| Variant | Default (Light) | Default (Dark) | Active / Pressed (`:active`) | Disabled (`:disabled`) | Loading |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary CTA** | Bg `#557DB5`, Text `#FFFFFF` | Bg `#FFFFFF`, Text `#000000` | `scale(0.97)`, Light bg `#3B5D8F` / Dark bg `#E5E9F0` | Opacity `0.42`, `pointer-events: none` | Inline `18px` crisp spinner matching ink color; button width locked |
| **Secondary CTA** | Bg `#EDF3FA`, Text `#000000`, `1px` border | Bg `#1B1F26`, Text `#FFFFFF`, `1px` border | `scale(0.97)`, subtle surface darken/lighten `6%` | Opacity `0.40` | Inline spinner in `--sc-text-secondary` |
| **Option Choice Pill** | Bg `#FFFFFF`, Text `#000000`, `1px` hairline | Bg `#121417`, Text `#FFFFFF`, `1px` hairline | Selected: `2px solid #557DB5` + `--sc-accent-soft` (Dark: `2px solid #FFFFFF` + `rgba(255,255,255,0.10)`) | Locked after submit; non-chosen dim to `0.55` | — |
| **Destructive CTA** | Bg `#FDECEC`, Text `#D94646` (solid `#D94646` inside confirm modal) | Bg `rgba(217,70,70,0.18)`, Text `#FF7B7B` | `scale(0.97)`, deeper crimson | Opacity `0.42` | White spinner on solid crimson |
| **Plain-Text Secondary (`Skip` / `Reset`)** | Unboxed transparent text in `--sc-text-secondary` (`15px`, `min-height: 44px` hit target) — Brilliant/Headspace restraint | Unboxed `--sc-text-secondary` | `opacity: 0.65`, `scale(0.97)` | `opacity: 0.35` | — |
| **Paywall Twin Buttons** | Two stacked full-width `52px` long rounded (`16px`) buttons (zero `"BEST VALUE"` starbursts, zero fake countdowns): (1) Primary **"Купить подписку за 50 звёзд"** / **"Subscribe for 50 Stars"**, (2) Secondary **"Продолжить бесплатно"** / **"Continue for Free"** (`10px` gap) | Top button `#FFFFFF` w/ `#000000` text; Bottom button `#1B1F26` w/ `#FFFFFF` text | Instant `scale(0.97)` + Telegram light impact haptic | Disabled while Stars invoice sheet is open | Spinner inside Stars CTA while awaiting Telegram payment callback |

---

## 6. Iconography System

### 6.1 Bottom Navigation Bar — 5 Custom Chunky Cartoon Icons in a Muse Floating Capsule
Combining the Duolingo chunky cartoon icon warmth (`media_1796398078572_fe0973cd.png`) with the **Muse floating full-capsule pill** architecture: Scrollify uses **5 bespoke colorful flat-vector cartoon icons (`26px`)** (no black outlines, rounded geometric silhouettes matching the Capybara visual bible) paired with crisp **`10.5px` single-word Inter 400 labels underneath** inside a low-chroma inner `9999px` active capsule:

| Order | Tab (RU / EN) | Custom Cartoon Icon Metaphor | Active State Treatment |
| :---: | :--- | :--- | :--- |
| **1** | **Лента** / **Feed** | Stacked rounded blue-and-cream vertical swipe card deck with a tiny upward swipe sparkle | Sits inside a full-height inner `9999px` low-chroma pill (`rgba(85,125,181,0.12)` light / `rgba(255,255,255,0.12)` dark) — zero harsh border clutter so colorful art pops; icon pops `scale(1.05)` via spring; label turns `#000000` / `#557DB5` (dark: `#FFFFFF`) |
| **2** | **Материалы** / **Topics** | Mini radial constellation of three colorful connected circles (blue hub + mint & amber satellites) | Same inner `9999px` low-chroma capsule + spring bounce |
| **3** | **Питомцы** / **Pets** | Cheerful round Capybara head silhouette in warm caramel `#C68B59` with peach cheeks (subtle lock dot for non-Premium users, tappable to preview Premium benefits) | Same inner `9999px` low-chroma capsule + gentle ear-wiggle pop |
| **4** | **Сохранённое** / **Saved** | Chunky golden-amber & `#557DB5` folded bookmark ribbon with soft shine | Same inner `9999px` low-chroma capsule + spring bounce |
| **5** | **Профиль** / **Profile** | Friendly rounded scholar badge / capybara-medallion bust in calm blue & cream | Same inner `9999px` low-chroma capsule + spring bounce |

- **Inactive State:** Full-color icon gently muted (`opacity: 0.72` light / `0.76` dark), no inner capsule fill, label in `--sc-text-secondary`.
- **Dimensions:** `26×26px` visual cartoon glyph + `2px` gap + `10.5px` single-word label inside each of 5 equal-width `flex: 1` inner slots (`56px` slot height inside the `64px` outer pill).

### 6.2 Educational Card Action Bar — 3 Minimalist `#557DB5` Icons
Placed horizontally centered on a single baseline directly below the card's primary content (Word Intro & every task card), in this **exact fixed order**:
1. **Озвучивание (Audio / TTS)** — Clean minimalist speaker wave glyph (`22px` stroke `1.8px` rounded caps, `#557DB5`).
2. **Подсказка (3-Stage Hint)** — Clean minimalist lightbulb glyph (`22px`, `#557DB5`) with 3 subtle micro-dots (`•••`) underneath indicating current stage (`0/3 -> 1/3 -> 2/3 -> 3/3`).
3. **Сохранить (Save Bookmark)** — Clean minimalist bookmark outline (`22px`, `#557DB5`) filling solid `#557DB5` when saved.

**State Matrix (Every Action Button is `48×48px` circular/soft-rounded `14px` tap target, `16px` gap between icons):**
| State | Visual Appearance | Micro-Animation |
| :--- | :--- | :--- |
| **Default** | Transparent or subtle `--sc-surface-subtle` pill, `#557DB5` stroke (`#7DA3D9` in dark mode for crisp 4.5:1+ contrast while preserving `#557DB5` hue family) | `pointerdown` -> `scale(0.92)` in `90ms` |
| **Active / Playing / Saved** | Soft `--sc-accent-soft` fill + `1.5px solid --sc-accent-border`; **Audio:** animated pulsing sound waves while ElevenLabs/Web Speech plays; **Hint:** stage dots fill sequentially (`1 -> 2 -> 3`); **Save:** bookmark morphs to solid fill | Spring pop `scale(1 -> 1.14 -> 1)` (`damping 0.72, response 0.34s`) + Telegram light haptic |
| **Disabled** | `opacity: 0.34`, `pointer-events: none` (e.g., Audio muted in Settings, Hint exhausted at stage 3, Save blocked at free 20-item cap triggers gentle shake + non-blocking Limit Modal instead of silent disable) | None (or polite horizontal `4px` nudge when Save limit reached) |

---

## 7. Educational Cards & All 8 Task Templates

### 7.1 Vertical Feed Architecture (`Лента`)
- **TikTok-Inspired Full-Height Vertical Swipe:** Each educational card occupies `100%` of the feed viewport between the top safe area and the bottom navigation bar (`calc(var(--tg-viewport-stable-height, 100dvh) - var(--sc-tabbar-total-h))`), snapping cleanly 1 card per swipe.
- **Uncluttered Top Space:** The upper third of the Feed viewport remains deliberately open and airy (no XP counters, no persistent streak bars, no cramped header bars). Only a minimal unobtrusive back button appears when browsing a specific topic feed from `Материалы` or `Сохранённое`.
- **Swipe Counting Rule:** A swipe increments the daily counter ONLY upon a completed snap to another card (up or down, seen or unseen). Cancelled drags that snap back to the same card do **not** consume a swipe.
- **Position Memory:** Last card ID and feed index persist per language direction (`ru_en` / `en_ru`).

### 7.2 Reusable Task Component Templates (8 Canonical Formats)
All templates share one container shell (`padding: 20px 16px`, centered vertical rhythm, bottom 3-icon bar `[Audio] [Hint] [Save]`):

1. **`word_intro` — Word Introduction Card (Signature Scrollify Feed Card)**
   - **Top Zone:** Clean open negative space (`~20%` breathing room).
   - **Center Focus:** Large pure-black (dark: white) target word (`wordHero`, `clamp(32px, 9.5vw, 42px)`), optional subtle part-of-speech / phonetic transcription caption (`13px` `--sc-text-secondary`).
   - **Blur-Reveal Translation:** Directly beneath (`12px` gap), translation rendered in `h3` (`18px`) with `filter: blur(8px); user-select: none;` and subtle hint label (`Нажми, чтобы открыть перевод` / `Tap to reveal translation`). Tapping smoothly unblurs (`260ms ease-out`, crisp scale `0.98 -> 1.0`) and reveals a concise 1-line contextual example sentence below (`15px`).
   - **Bottom Action Row:** `[Audio] [Hint] [Save]` centered on one horizontal baseline.

2. **`chat_dialogue` — Contextual Messenger Dialogue**
   - **Natural Header:** `"Продолжи переписку"` / `"Continue the chat"` (NEVER labeled `"Мессенджер"`).
   - **Layout:** Clean compact chat thread inside a soft `--sc-surface` rounded `20px` panel (`1px` hairline): 2–3 incoming friend bubbles (`--sc-surface-subtle`, left-aligned, rounded `16px 16px 16px 4px`) establishing clear context + 1 dashed/highlighted outgoing reply bubble (`right-aligned`) awaiting completion.
   - **Interaction:** 3–4 compact full-width reply option pills below (`12px` gap). Choosing fills the outgoing bubble smoothly before triggering feedback.

3. **`two_columns` — Matching Pairs**
   - **Header:** `"Соедини пары"` / `"Match the pairs"`.
   - **Layout:** Balanced 2-column grid (`grid-template-columns: 1fr 1fr; gap: 10px 12px`): Left column = user's native language (4–5 pills), Right column = target language (4–5 pills), each `min-height: 50px`, `14px` radius.
   - **Visual Feedback:** Selected pill highlights (`2px solid #557DB5` + `--sc-accent-soft`); correct pair flashes `#E6F7EA` + `#2EA043` border (`320ms`) then settles into a calm muted resolved state (`opacity: 0.42`, subtle checkmark); wrong pair flashes soft crimson `#FDECEC` + gentle `6px` horizontal shake (`280ms`) and releases so the user immediately retries without punishment.

4. **`image_guess_mcq` — Image Guess (Multiple Choice)**
   - **Header:** `"Что изображено?"` / `"What is this?"`.
   - **Illustration Frame:** Centered `1:1` custom flat-vector illustration (`clamp(156px, 44vw, 204px)`) inside a crisp `--sc-surface` `20px` frame with `1px` hairline.
   - **Options:** 2×2 grid or 4 stacked rounded choice pills (`12px` gap).

5. **`image_guess_input` — Image Guess (Typed Input)**
   - **Header:** `"Напиши слово"` / `"Type the word"`.
   - **Illustration Frame:** Same `1:1` custom flat-vector illustration frame (`clamp(144px, 38vw, 184px)` — slightly compact so the virtual keyboard never buries the image).
   - **Input Field:** Soft-tinted `--sc-surface-subtle` input (`52px` height, `14px` radius, `17px` ink, `2px solid #557DB5` focus border) + primary `"Проверить"` / `"Check"` button. Tolerant matching ignores extra whitespace, casing, and minor punctuation while still explaining exact spelling if wrong.

6. **`standard_quiz` — Vocabulary, Grammar & Reading Quiz**
   - **Header:** Natural contextual prompt (`"Выбери правильный вариант"` / `"Choose the best answer"`).
   - **Prompt Card:** Sentence or question in `h2` (`22px`) inside a calm `--sc-surface` card (with blank underlined cleanly in `#557DB5` when fill-in-the-blank).
   - **Options:** 4 full-width stacked Preply-contrast option pills (`12px` gap).

7. **`grammar_card` — Micro Grammar Explanation**
   - **Header:** Concise topic pill (`"Правило"` / `"Quick Rule"`) + rule title in `h2` (`22px`).
   - **Structure:** Short 2-line plain explanation (`15px`), followed by 2 high-contrast example rows inside `--sc-surface` (`16px` radius) highlighting the grammar pattern in a soft `#557DB5` pill (never coloring the entire sentence blue), plus an optional 2-option quick comprehension check right on the card.

8. **`sentence_builder` — Word-Bank Sentence Assembly**
   - **Header:** `"Собери предложение"` / `"Build the sentence"` + source prompt sentence (`h3`, `18px`).
   - **Answer Tray:** Two crisp horizontal rule lines (`min-height: 88px`) where tapped word chips fly/snap smoothly in sequence.
   - **Word Bank (Duolingo Zero-Shift Rule):** Each available word tile sits inside a **fixed recessed ghost slot** (`--sc-surface-subtle`, `1px` dashed/hairline outline, exact tile dimensions). When moved to the tray, its empty recessed slot remains visible below so neighboring tiles NEVER jump or reflow. Tapping a placed chip returns it straight to its original slot.

### 7.3 3-Stage Progressive Hint Drawer
Tapping the `Hint` icon opens a clean compact inline card/sheet above the action row (no full-screen interruption):
- **Stage 1 (`Подсказка 1/3`):** Gentle directional nudge (context cue, first letter, or grammar category) letting the learner solve independently.
- **Stage 2 (`Подсказка 2/3`):** Concrete clue (eliminates distractors or shows structural formula).
- **Stage 3 (`Разбор 3/3`):** Complete plain-language breakdown explaining the exact right answer and *why* it works.

### 7.4 Plain-Language Error Feedback & Duolingo-Inspired Celebration VFX
- **Wrong Answer Sheet (Never Just Red + "Неправильно"):** Slides up smoothly (`sheetPresent` spring) in soft error tint (`#FDECEC` light / `#271518` dark, `24px` top corners). Displays a calm circular cross icon, reassuring title (`"Почти получилось"` / `"Not quite — here’s why"`), **1–2 plain-language explanatory sentences** referencing the exact rule/meaning, the right answer clearly shown, and a primary `"Понятно"` / `"Got it"` CTA.
- **Correct Answer & Streak Celebration VFX (From User Reference `media_1796398159474_00b33d83.jpg`):**
  - Selected answer turns crisp green (`#E6F7EA` fill + `#2EA043` border).
  - **Rising Scalloped Wave Feedback Sheet:** Soft green cloud-scallop SVG silhouette rises cleanly along the top edge of the bottom feedback banner (`sheetPresent` spring) displaying check circle + positive label (`"Отлично!"` / `"Awesome!"`), earned reward pill (`+5 🍊` / `+15 XP` when eligible), and full-width `"Дальше"` / `"Continue"` button.
  - **Streak / First-Try Clean Burst:** On clean first-try answers or `3+` streak, crisp white outlined sticker typography (`ОТЛИЧНО!` / `PERFECT!` / `БЕЗУПРЕЧНО!`) with `#F08A24` warm orange outline + 6–8 radiating gold lightning arcs and rounded square confetti specks pop for `620ms` (`gestureMomentum` spring) above the card — strictly skipped in `prefers-reduced-motion` (replaced by clean instant wave banner fade).

---

## 8. Mascot Bible — The Scrollify Capybara

The Scrollify Capybara is both brand ambassador and virtual pet — inspired by Duolingo's Duo in **simplicity of silhouette, expressive readability at 32px, and emotional range**, while remaining 100% original.

### 8.1 Canonical Anatomy & Consistency Rules (Locked to `capybara_master`)
- **Style:** Clean modern flat 2D vector illustration, zero harsh black outlines, zero realistic fur noise, zero glossy 3D plastic shaders. Soft internal shading in `#A36A3E` defines volume.
- **Head-to-Body Proportions:** Friendly chibi-balanced ~`1 : 1.15` head-to-body ratio (adult base); rounded square-oval head seamlessly merging into a cozy pear-bean seated torso.
- **Snout / Muzzle:** Iconic broad flat-topped capybara rectangular-oval snout patch in soft cream (`#F5E2CC`) occupying ~`38%` of head width; rounded espresso bean nose (`#2B1E17`) with a soft lighter warm-grey oval sheen; centered clean `w`-shaped gentle smile (`#2B1E17`).
- **Eyes:** Warm espresso (`#2B1E17`) rounded ovals with **two crisp white circular catchlights** (one larger upper-right dot, one tiny lower-left dot) — never hollow anime eyes.
- **Ears:** Two small rounded semi-circles perched high on the crown (`#C68B59` outer, `#A36A3E` inner fold).
- **Cheeks & Belly:** Soft horizontal peach blush ovals (`#F2A490`) beneath eyes; cream oval belly patch (`#F5E2CC`).
- **Limbs:** Four short, stubby rounded paws with **three tiny warm chestnut (`#A36A3E`) toe ticks**; gently rounded specular pill highlights (`#E2B486`) along forehead slope and curved back.
- **Consistency Rule:** Every stage, emotion, mood check-in, and promo pose MUST preserve this exact face geometry, snout patch shape, color hex palette, and soft flat-vector linework so every graphic unmistakably depicts the **same character**.

### 8.2 Eight Growth Stages (Synced with `content/economy.json`)
Growth is driven strictly by educational XP (auto-earned via genuine task completions — never calendar days alone):

| Stage | Min XP | Name (RU / EN) | Render Scale | Visual Progression | Asset Path |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **1** | `0` | Малыш-капибара / Baby Capy | `0.72` | Tiny ultra-chubby round baby bean, extra-large head ratio (`1.2:1`), oversized curious eyes, tiny stubby paws | `/assets/pet/stages/stage_1.png` |
| **2** | `45` | Любопытный детёныш / Curious Pup | `0.78` | Slightly taller seated bean, ears slightly perkier, one paw lifted slightly in friendly curiosity | `/assets/pet/stages/stage_2.png` |
| **3** | `120` | Игривый исследователь / Playful Explorer | `0.83` | More balanced torso, energetic happy posture, bright attentive eyes, fuller cheek blush | `/assets/pet/stages/stage_3.png` |
| **4** | `240` | Юный ученик / Young Learner | `0.88` | Confident upright sit, clearer boxy capybara snout definition, calm focused expression | `/assets/pet/stages/stage_4.png` |
| **5** | `400` | Подросток-капибара / Teen Capy | `0.92` | Noticeably broader shoulders and relaxed back curve, smooth caramel highlights, mature friendly smile | `/assets/pet/stages/stage_5.png` |
| **6** | `620` | Уверенный путник / Confident Traveler | `0.95` | Full rounded adult silhouette emerging, serene poised posture, steady warm eyes | `/assets/pet/stages/stage_6.png` |
| **7** | `900` | Мудрый наставник / Wise Companion | `0.98` | Plump stately adult capybara, ultra-calm warm zen gaze, soft tuft accent near crown | `/assets/pet/stages/stage_7.png` |
| **8** | `1250` | Взрослый мастер-капибара / Grand Master Capy | `1.00` | Full majestic cozy adult capybara — iconic relaxed sage posture, rich caramel warmth, radiant serene smile | `/assets/pet/stages/stage_8.png` |

### 8.3 Seven Pet Emotions (Synced with `backend/app/services/economy.py`)
| Emotion Key | RU / EN | Expression Details | Trigger Condition |
| :--- | :--- | :--- | :--- |
| `calm` | Спокойная / Calm | Soft relaxed open eyes, gentle closed `w`-smile, settled paws | Default baseline or gentle companion during tired/bad user mood |
| `happy` | Радостная / Happy | Arched closed happy `^ ^` eyes, wide warm open smile, slight bouncy lift, bright cheeks | Immediately after auto-feeding or active `5+` answer streak |
| `content` | Довольная / Content | Half-lidded serene spa-day eyes, cozy peaceful smile, glowing peach blush | Within 4 hours after feeding |
| `sleepy` | Сонная / Sleepy | Droopy heavy eyelids, tiny rounded `o` yawn or gentle `zZz` bubble, slouched cozy shoulders | Away `>= 36 hours` (non-punitive) |
| `curious` | Заинтересованная / Curious | Slight `6°` head tilt, one raised tiny brow, widened sparkling eyes, front paw tucked near chin | Brand-new pet (`xp == 0`) or onboarding discovery screens |
| `surprised` | Удивлённая / Surprised | Round wide eyes, perked-up ears, small rounded open `o` mouth, lifted front paws | Unlocking a stage-up milestone or tapping a surprise shop try-on |
| `sad` | Немного грустная / Slightly Sad | Softly angled inner brows, glistening downturned mouth, tucked paws | Away `>= 96 hours` — gently misses the learner, **never sick, starving, or dying** |

### 8.4 Five Daily Mood Check-In Capybara Illustrations (Headspace Calm Spec)
Shown **once per day after 00:00 local time** on first app open, framed with **Headspace-grade serenity (`80%+` open negative space, tiny confident `scrollify` brand anchor at top, calm soft dome/arch framing behind the mood capybara)** and a plain-text `"Пропустить"` / `"Skip"` action below (zero ads, zero guilt, zero medical claims):
1. `ideal` (**Идеальное / Amazing**) — Radiant joyful capybara with tiny sparkle stars and happy `^ ^` eyes -> Standard feed difficulty.
2. `good` (**Хорошее / Good**) — Warm smiling relaxed capybara with steady bright eyes -> Standard feed difficulty.
3. `tired` (**Уставшее / Tired**) — Cozy yawning capybara with half-closed sleepy eyes -> **Gentle session easing** (shorter tasks, familiar review, easier vocabulary; never lowers level or wipes progress).
4. `angry` (**Злое / Frustrated**) — Puffed-cheek grumpy-cute furrowed-brow capybara -> **Gentle session easing**.
5. `bad` (**Плохое / Down**) — Softly tucked-in comforting capybara with gentle empathetic gaze -> **Gentle session easing**.

### 8.5 Signature Mascot Micro-Interactions & Special Poses
- **Petting Heart Animation (Pets Screen):** Tapping the capybara triggers (1) instant tactile squish (`scale(1.04, 0.95)` in `110ms`) + brief transition into affectionate happy-blush face + soft haptic tap, (2) a small warm coral-red flat-vector heart spawns beside the top-right of her head and drifts upward `28px` while fading (`petHeart` spring, `850ms`), (3) smooth return to baseline emotion.
- **Paywall Invite Pose (`capybara_paywall_invite`):** Warm charming front-facing capybara leaning slightly forward with both stubby front paws outstretched invitingly toward the user — friendly, never begging or manipulative.
- **Empty Saved State Pose (`capybara_saved_empty`):** Curious capybara gently holding a tiny `#557DB5` bookmark card beside a subtle caption explaining how to save cards from the Feed.

---

## 9. App Logo Specification

- **Concept (Locked to `app_icon_pool_float`):** Strictly **90-degree top-down bird's-eye view** of the cartoon Scrollify Capybara lying relaxed on its back on a **transparent ribbed inflatable pool mattress** (clearly recognizable inflated pillow headrest bolster + vertical translucent air chambers — NOT a beach lounge chair).
- **Pose:** Playfully relaxed, slightly anthropomorphic chill vibe — front paws tucked cozily behind head, hind feet resting naturally at the bottom edge of the float, happy closed `^ ^` eyes, peach cheeks, cream belly oval — unmistakably an adorable cartoon capybara (never a human in a suit).
- **Water Background:** Solid brand blue `#557DB5` stylized pool surface with concentric minimalist rounded wave arc strokes in `#BCE1FA`.
- **Small-Size Legibility Test:** Centered vertical pool float occupies `~70%` icon height with crisp contrast between warm `#C68B59` fur, icy-white translucent float, and `#557DB5` water — cleanly readable at `1024px` (App Store), `180px` (iOS Home Screen), `64px` (Telegram Bot avatar), and `24px` (favicon/header mark).

---

## 10. Pet Accessories, Toys & Anchor Compositing Spec

### 10.1 Slot Compatibility & Anti-Overlap Rules
- **Accessories (`max 3 simultaneous`, 1 item per slot):**
  - `head`: `acc_yuzu_hat` (20🍊), `acc_bucket_hat` (35🍊), `acc_grad_cap` (60🍊)
  - `eyes`: `acc_sun_glasses` (30🍊), `acc_round_glasses` (40🍊)
  - `neck`: `acc_blue_scarf` (25🍊), `acc_bowtie` (45🍊)
  - Equipping a new item in an occupied slot automatically replaces the previous item in that slot — guaranteeing **zero awkward visual collisions** (e.g., never two hats stacked).
- **Toys (`max 2 simultaneous`, left & right floor spots):**
  - `toy_rubber_duck` (25🍊), `toy_orange_ball` (30🍊), `toy_mini_book` (40🍊), `toy_paper_boat` (50🍊)
  - Assigned deterministically to `toy_left` (index 0) and `toy_right` (index 1).
- **Pre-Purchase Live Try-On:** Tapping any shop item opens a compact preview sheet displaying the user's **actual current capybara stage + currently equipped other-slot items + previewed item composited live** before confirming the Orange spend.

### 10.2 Bounded Pet Stage (Finch Pattern) & Layered Anchor Table (Synced with `content/economy.json`)
Following **Finch's** calm pet-sanctuary architecture, the Capybara resides inside a **bounded matte pastel stage occupying `~38%` of viewport height** (zero heavy drop shadows, soft rounded horizon mound, pet name centered above, right-edge compact Shop pill, and a calm iOS-style matte wardrobe/storage sheet `#F3F4F6` / `#F5F8FC` light, `#121417` dark below). Inside the bounded stage sits the square compositing canvas (`position: relative; aspect-ratio: 1 / 1; width: min(260px, 68vw)`). Z-order: `toy_left`/`toy_right` (`z: 1`) -> `capybara_stage` (`z: 2`) -> `neck` (`z: 3`) -> `eyes` (`z: 4`) -> `head` (`z: 5`) -> `petting_heart` (`z: 6`).

| Stage | Base Scale | `head` (`x%, y%, s`) | `eyes` (`x%, y%, s`) | `neck` (`x%, y%, s`) | `toy_left` (`x%, y%, s`) | `toy_right` (`x%, y%, s`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | `0.72` | `50, 24, 0.78` | `50, 40, 0.78` | `50, 60, 0.76` | `19, 76, 0.85` | `81, 76, 0.85` |
| **2** | `0.78` | `50, 23, 0.82` | `50, 39, 0.82` | `50, 59, 0.80` | `18, 76, 0.88` | `82, 76, 0.88` |
| **3** | `0.83` | `50, 22, 0.86` | `50, 38, 0.86` | `50, 58, 0.85` | `17, 76, 0.90` | `83, 76, 0.90` |
| **4** | `0.88` | `50, 21, 0.90` | `50, 37, 0.90` | `50, 57, 0.88` | `17, 77, 0.92` | `83, 77, 0.92` |
| **5** | `0.92` | `50, 20, 0.94` | `50, 36, 0.94` | `50, 57, 0.92` | `16, 77, 0.95` | `84, 77, 0.95` |
| **6** | `0.95` | `50, 19, 0.96` | `50, 35, 0.96` | `50, 56, 0.95` | `16, 78, 0.98` | `84, 78, 0.98` |
| **7** | `0.98` | `50, 18, 0.98` | `50, 35, 0.98` | `50, 56, 0.98` | `15, 78, 1.00` | `85, 78, 1.00` |
| **8** | `1.00` | `50, 18, 1.00` | `50, 34, 1.00` | `50, 56, 1.00` | `15, 78, 1.00` | `85, 78, 1.00` |

> Every accessory and toy PNG exports with a **true transparent alpha channel** and is centered on its natural attachment pivot so `transform: translate(-50%, -50%) scale(anchor.scale)` aligns cleanly across all 8 growth stages.

---

## 11. Achievements System (8 Custom Illustrated Badges)

Crafted to Duolingo & Ozon collectible visual standards — **strictly zero emoji fallbacks**. Displayed in a clean 2-column or 4-column scrollable badge grid inside Profile:

| ID | Title (RU / EN) | Condition (Server-Verified) | Custom Flat-Vector Badge Art | Asset Path |
| :--- | :--- | :--- | :--- | :--- |
| `novice` | Новичок / First Steps | `10` completed feed swipes | Sprouting fresh green leaf rising from a calm blue swipe card | `/assets/achievements/novice.png` |
| `scroller` | Скроллер / Scroller | `100` completed feed swipes | Dynamic blue-and-gold layered card cascade with upward breeze swooshes | `/assets/achievements/scroller.png` |
| `checkpoint` | Чекпоинт / Checkpoint | `10` unique materials ever saved | Gloss-free flat-vector golden flag planted on a crisp `#557DB5` bookmark | `/assets/achievements/checkpoint.png` |
| `bookworm` | Заучка / Bookworm | `100` unique materials ever saved | Cozy stack of pastel-blue & cream books topped by round reading glasses | `/assets/achievements/bookworm.png` |
| `caring_owner` | Заботливый хозяин / Caring Owner | `10` automatic capybara feedings | Warm glowing tangerine orange cradled by a tiny peach heart crest | `/assets/achievements/caring_owner.png` |
| `flawless` | Безупречно / Flawless | `10` consecutive correct answers | Sparkling diamond-faceted gold star medallion with soft blue ribbon | `/assets/achievements/flawless.png` |
| `word_expert` | Знаток / Word Expert | `50` mastered words | Open illustrated lexicon book radiating crisp speech-bubble sparks | `/assets/achievements/word_expert.png` |
| `language_master` | Мастер языка / Language Master | `10` mastered grammar topics | Classic royal-blue & gold scholar mortarboard crest with laurel twigs | `/assets/achievements/language_master.png` |

- **Locked State:** Badge illustration rendered with `filter: grayscale(100%) opacity(0.38)` inside `--sc-surface-subtle` (`16px` radius), title in `--sc-text-secondary`, compact `3px` progress bar + tabular count (`4 / 10`).
- **Unlocked State:** Crisp full-color illustration inside `--sc-surface`, `1.5px solid --sc-accent-border`, subtle unlocked date caption.
- **Unlock Celebration Toast:** Non-blocking floating top capsule (`20px` radius, frosted `--sc-chrome`, badge thumbnail `36px` + `"Новое достижение!"` + title) springs down from top safe area (`sheetPresent`, stays `3.2s`, swipe-up dismissible, medium success haptic).

---

## 12. Radial "Кружочки" Knowledge Map (`Материалы`)

Faithful to the user's `"Кружочки"` constellation reference (`media_1796397782963_c2323fe7.jpg`), replacing dull vertical lesson lists with an interactive 3-tier spatial knowledge map:

- **3-Tier Node Geometry:**
  - **Tier 0 (Core Hub):** `92px` diameter (`radius_factor: 0.0`) — active target language (`Английский` / `Русский`).
  - **Tier 1 (6 Primary Topic Hubs):** `72px` diameter (`radius_factor: 0.48`) — `Family`, `Appearance`, `Daily Life`, `Food`, `Travel`, `Core Grammar`.
  - **Tier 2 (10 Subtopic Satellites):** `56px` diameter (`radius_factor: 0.90`) — radiating from their parent Tier-1 hub.
- **Connecting Lines:** Clean `1.5px` straight SVG vectors linking each child center to its parent center (`rgba(0,0,0,0.12)` light / `rgba(255,255,255,0.18)` dark; turns `#557DB5` when child is `in_progress` or `#2EA043` when `completed`).
- **5 Distinct Topic States (Synced with `compute_topic_map_states`):**
  | State Key | Label (RU / EN) | Circle Fill & Border | Visual Indicator |
  | :--- | :--- | :--- | :--- |
  | `not_started` | Ещё не изученная / Not Started | Light `#EDF3FA` + `1px` subtle hairline; Dark `#16191E` + `1px` hairline | Soft muted topic artwork (`opacity: 0.58`) |
  | `available` | Доступная / Available | Light `#FFFFFF` + `2px solid #557DB5`; Dark `#1B1F26` + `2px solid #7DA3D9` | Full-color topic icon, crisp interactive invitation |
  | `in_progress` | Изучается сейчас / In Progress | Soft `#557DB5` tint fill (`14%` / `24%`) | Animated SVG radial progress ring (`3px` stroke `#557DB5`) showing exact `progress_pct%` |
  | `completed` | Пройденная / Completed | Soft green tint (`#E6F7EA` / `rgba(46,160,67,0.20)`) + `2px solid #2EA043` | Compact green check badge pinned at top-right rim (`18px`) |
  | `needs_review` | Требует повторения / Needs Review | Soft amber tint (`#FFF6E5` / `rgba(229,154,36,0.22)`) + `2px solid #E59A24` | Small warm amber refresh dot pinned at top-right rim |
- **Pan & Zoom Physics:** Direct 1:1 finger pan + pinch zoom (`0.75×` to `1.65×`) plus unobtrusive bottom-right floating `+/−/Center` pill controls (`40px` frosted glass) for one-handed use. Tapping any circle opens a brief floating summary sheet (topic title, mastery progress, material count, `"Открыть карточки"` CTA) or jumps straight into that topic's vertical feed.
- **Saved Section Circle Reuse (`Сохранённое`):** Saved materials group automatically by topic into clean circular topic badges (`80px` diameter) with a tabular count badge (`6`) pinned top-right. Tapping opens a vertical feed containing only saved cards from that topic.

---

## 13. Muse Floating Capsule Bottom Navigation Bar & Safe-Area Architecture

Adopted directly from **Muse (iOS)** and fused with Scrollify's 5 playful cartoon flat-vector icons:
- **Fixed 5-Tab Order:** `1. Лента` · `2. Материалы` · `3. Питомцы` · `4. Сохранённое` · `5. Профиль`.
- **Floating Capsule Geometry:**
  - `position: fixed; left: 16px; right: 16px; bottom: calc(14px + env(safe-area-inset-bottom, 0px));` (max-width `420px`, auto-centered on tablets/desktop WebViews).
  - Outer shell: `height: 64px; padding: 4px 6px; border-radius: 9999px;`.
- **Translucent Surface & Elevation:**
  - **Light Theme:** `background: rgba(255, 255, 255, 0.90); backdrop-filter: blur(16px) saturate(180%); border: 1px solid rgba(0, 0, 0, 0.06); box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);`.
  - **Dark Theme:** `background: rgba(22, 24, 29, 0.90); backdrop-filter: blur(16px) saturate(180%); border: 1px solid rgba(255, 255, 255, 0.10); box-shadow: 0 4px 18px rgba(0, 0, 0, 0.48);`.
  - Under `prefers-reduced-transparency: reduce`, backdrop blur disables and surface switches to opaque `--sc-surface`.
- **5 Equal Slots & Low-Chroma Inner Active Capsule:**
  - 5 equal slots (`display: grid; grid-template-columns: repeat(5, 1fr); gap: 2px;`), each containing a `26px` cartoon flat-vector icon + crisp `10.5px` single-word label underneath.
  - **Active slot:** Sits inside a sliding/morphing full-pill (`border-radius: 9999px`) low-chroma inner capsule (`rgba(85, 125, 181, 0.12)` light / `rgba(255, 255, 255, 0.12)` dark) so colorful cartoon icons pop cleanly without color clash.
  - **Inactive slots:** Icons gently muted (`opacity: 0.72` light / `0.76` dark), labels in `--sc-text-secondary`.
- **Subtle Bottom Canvas Gradient Fade:** A non-interactive `pointer-events: none` bottom edge gradient (`height: calc(96px + env(safe-area-inset-bottom, 0px))`, fading smoothly from `transparent` to `var(--sc-bg)`) sits behind the floating capsule so scrolling content fades organically beneath the island instead of hard-clipping.
- **Scroll Content Clearance:** Scrollable views apply `padding-bottom: calc(96px + env(safe-area-inset-bottom, 0px))`; full-height vertical Feed cards reserve clean bottom clearance above the floating capsule so the `[Audio] [Hint] [Save]` action row never collides with the bar.

---

## 14. Diagnostic Charts, Profile & Settings

### 14.1 Diagnostic Results & Charts
- **Header:** Estimated CEFR pill (`A1`–`B2+`) + friendly level name (`Новичок` / `Любитель` / `Средний` / `Лучший`) + **honest disclaimer caption** (`"Это предварительная оценка по 10 вопросам — маршрут будет уточняться по мере обучения"`).
- **4-Skill Chart:** Clean dual-representation card showing **Vocabulary**, **Grammar**, **Reading & Comprehension**, and **Listening** (`0–100%`) using sleek rounded `10px` horizontal progress tracks (`#557DB5` fill, `#EDF3FA` / `#1B1F26` track, tabular `%` right-aligned) paired with a crisp compact 4-axis SVG spider/diamond chart above.
- **Strengths & Personal Route:** Strengths shown as calm `#E6F7EA` / `#2EA043` pills; 4-step numbered personal learning route cards tapping directly into recommended topics.

### 14.2 Profile & Apple-Style Grouped Settings
- **Profile Header:** Top-left `56px` circular Telegram user avatar (clean monogram fallback on `--sc-accent-soft` if no photo), right-aligned `@username` (or `first_name` fallback) in `h2` (`22px`), and below it a quiet copyable pill displaying the permanent **7-digit Scrollify ID** (`ID 4829104`, `tabular-nums`, independent of Telegram ID).
- **Achievements Grid:** 8 custom illustrated badges (Section 11).
- **Compact Learning Stats (2×2 Inset Card):** Current Level (`A2`), Mastered Words (`42`), Correct Answers (`138`), Completed Topics (`3`) — all `tabular-nums`, pure black/white values, quiet secondary labels.
- **Settings (`Настройки`):** Apple Health-style grouped inset white/dark cards (`16px` radius, `1px` hairlines, `52px` row height, `>` chevrons and native pill switches):
  1. Theme (`Светлая` / `Тёмная` segmented switch)
  2. Interface Language (`Русский -> English` / `English -> Русский` with reassurance note that progress for each language stays saved separately)
  3. Subscription (`Scrollify Premium` active + exact expiry date, or `Бесплатный план` -> open paywall)
  4. Audio / Voiceover toggle (`ElevenLabs` + Web Speech fallback)
  5. Reduced Motion accessibility toggle (syncs with OS `prefers-reduced-motion`)
  6. Retake Diagnostic (`>` disclosure)
  7. Delete Account (crimson destructive row opening explicit 2-step confirmation sheet).

---

## 15. Animation & Fluid Motion Principles

Grounded in Apple WWDC *Designing Fluid Interfaces*, Opal's tactile precision, and Duolingo's rewarding moments:
1. **Kill Input Latency:** Every interactive button, chip, and tab highlights on `pointerdown` (`scale(0.97)` in `90ms`), never waiting for `click`.
2. **Interruptible Springs Over Linear CSS:**
   - **UI Default (`uiDefault`):** `damping 1.0, response 0.35s` (critically damped, smooth, zero bounce — tabs, cards, modals, toggles).
   - **Gesture & Celebration (`gestureMomentum`):** `damping 0.78, response 0.38s` (subtle natural overshoot ONLY after momentum flicks, card snaps, or celebratory badges).
   - **Sheet Arrival (`sheetPresent`):** `damping 0.86, response 0.32s` (feedback wave, hint drawer, shop preview).
3. **1:1 Vertical Feed Swipe Physics:**
   - Drag tracks pointer 1:1 after `10px` vertical hysteresis.
   - At release, project landing position with Apple's exponential decay formula: `projected = currentY + (velocityY / 1000) * (0.998 / (1 - 0.998))` and commit to next/prev card if projected crosses threshold or distance exceeds `22%` viewport height, handing off exact release velocity to the spring.
   - At the first/last card boundary, apply progressive rubber-band resistance: `offset = (overshoot * dim * 0.55) / (dim + 0.55 * Math.abs(overshoot))`.
4. **Multimodal Harmony (Telegram Haptics):** Fire `Telegram.WebApp.HapticFeedback` on the **exact same frame** as visual commits: `impactOccurred('light')` on option tap / tab switch / blur reveal; `notificationOccurred('success')` on correct wave arrival / achievement unlock; `notificationOccurred('warning')` on wrong pair / limit reached.
5. **Accessibility (`prefers-reduced-motion` & in-app toggle):** Disable all springs, confetti bursts, card slides, and rubber-banding; replace with gentle `160ms` opacity cross-fades while keeping every functional color/state indicator intact.

---

## 16. Loading, Empty, Error, Offline & Limit States

| State | Design Behavior |
| :--- | :--- |
| **App Splash** | Solid `#557DB5` Scrollify Cobalt liquid layer (`<svg>` wave) with dedicated welcoming Capybara mascot (`assets/mascot/capybara_splash.png`, `184×184px`) centered in the middle and lowercase white `scrollify` (`Inter Regular 400`, `28px`, `#FFFFFF`) at the bottom (`bottom: calc(36px + var(--safe-bottom))`). After loading & asset preloading finish with the main UI pre-mounted underneath, the `#557DB5` liquid drains smoothly top-to-bottom at 60fps (`1.58s`) with a soft stylized organic wave border — smoothly catching and carrying the mascot downward, then sweeping `scrollify` downward off-screen while progressively uncovering the live interface behind it (zero fade-out, zero splashes). |
| **Content Loading** | Calm tonal skeleton shimmer (`--sc-surface-subtle`, `1.4s` soft sweep) shown only if network fetch exceeds `180ms`. |
| **Empty Saved (`Сохранённое`)** | Centered `capybara_saved_empty` illustration (`160px`), calm heading (`"Пока нет сохранённых карточек"`), 1-line explanation of the bookmark icon in the Feed, and a clean `"Перейти в ленту"` button. |
| **Inline Error & Retry** | Soft error pill card with plain-language message and direct `"Повторить"` button — never raw HTTP codes or blank screens. |
| **Offline / Reconnecting** | Subtle non-blocking top status pill (`"Нет сети — переподключаемся..."`) with automatic exponential backoff reconnect; local UI actions queue safely or guard server mutations until online, confirming `"Подключение восстановлено"` for `2s` on recovery. |
| **Free Limit Modal (20 Swipes / 20 Saves / Locked Pets)** | Polite, respectful bottom sheet (`24px` top corners) with mini capybara header, clear explanation (e.g., daily swipes reset at `00:00` local time, or delete a saved card to free a slot), twin buttons (**"Подключить Premium — 50 звёзд"** + **"Закрыть"**). **Never locks out Settings, Profile, Materials map browsing, or Saved management.** |

---

## 17. Native Swift / SwiftUI Portability Mapping

Every Scrollify web token maps 1:1 to a native iOS SwiftUI equivalent so future iOS engineering preserves pixel-accurate visual parity:

| Scrollify Token / Pattern | Web (Telegram Mini App CSS) | Native iOS (SwiftUI) |
| :--- | :--- | :--- |
| Brand Accent | `var(--sc-accent)` (`#557DB5`) | `Color("BrandBlue")` (Asset Catalog) |
| Canvas Background | `var(--sc-bg)` (`#F5F8FC` / `#000000`) | `Color("CanvasBackground")` (Light/Dark Asset) |
| Primary Text | `var(--sc-text)` (`#000000` / `#FFFFFF`) | `Color.primary` / `Color("TextPrimary")` |
| Display Heading (`28px`) | `font: 400 28px/1.16 var(--sc-font-display)` | `Font.system(size: 28, weight: .regular, design: .default)` |
| Body Copy (`15px`) | `font: 400 15px/1.48 var(--sc-font-body)` | `Font.custom("Inter-Regular", size: 15, relativeTo: .subheadline)` |
| Tabular Numbers | `font-variant-numeric: tabular-nums` | `.monospacedDigit()` |
| Card Radius (`20px`) | `border-radius: var(--sc-radius-xl)` | `RoundedRectangle(cornerRadius: 20, style: .continuous)` |
| Hairline Border | `1px solid var(--sc-border)` | `.overlay(RoundedRectangle(...).strokeBorder(Color("BorderHairline"), lineWidth: 1))` |
| Floating Capsule Bar | `border-radius: 9999px; backdrop-filter: blur(16px)` | `Capsule().fill(.regularMaterial).shadow(color: .black.opacity(0.06), radius: 8, y: 4)` |
| Default UI Spring | `uiDefault` (`damping 1.0, response 0.35`) | `.spring(response: 0.35, dampingFraction: 1.0)` |
| Gesture / Flick Spring | `gestureMomentum` (`damping 0.78, response 0.38`) | `.spring(response: 0.38, dampingFraction: 0.78)` |
| Press Micro-Interaction | `:active { transform: scale(0.97); }` | Custom `ButtonStyle` (`scaleEffect(configuration.isPressed ? 0.97 : 1.0)`) |
| Safe Areas | `env(safe-area-inset-bottom)` | Native `.safeAreaInset(edge: .bottom)` |

---

## 18. Duolingo-Aligned Tactile Matte System, 6-Stage Curriculum & Zero-Idle-Animation Standard

### 18.1 Tactile Pseudo-3D Geometry & Matte Finish Rules
Inspired by Duolingo's tactile mobile learning controls while staying strictly inside Scrollify's cobalt/light/dark palette (`#557DB5`, `#F5F8FC`, `#000000`):
- **Matte Flat-Vector Surfaces Only:** Never apply glossy inner glass streaks (`.map-cap-gloss`), neon outer halos, or harsh metallic gradients on buttons or map nodes. Depth comes strictly from a crisp top cap (`border: 2–3px`) paired with a solid, darker extruded bottom lip (`3.5–9px`).
- **Component Lip & Radius Matrix:**
  | Component | Border Radius | Rest Bottom Lip | Active Press Travel | Light Lip Color | Dark Lip Color |
  | :--- | :---: | :---: | :---: | :---: | :---: |
  | Primary Tactile CTA / Chat Option | `14–16px` | `3.5–4px` | `translateY(2.5–3px)` (`90–110ms`) | Darker surface / `#36547F` | `#0B0E13` / `#284066` |
  | Word-Bank Tile (`.word-token`) | `14px` | `3px` | `translateY(2.5px)` | `#C8D6E8` | `#0B0E13` |
  | Pets Shop & Storage Side Buttons | `20px` | `4px` | `translateY(3px)` | `#BCCCE0` | `#0D121A` |
  | Materials Topic Nodes (Tier 0 / 1 / 2) | `50%` | `9px / 7px / 6px` (`4px` locked) | `translateY(var(--node-depth))` (`95ms`) | Semantic lip (`#36547F`, `#1F7A31`, `#BF6814`, `#B5C1D2`) | `#3A5985`, `#1E6D40`, `#9C530D`, `#0D1117` |

### 18.2 Zero-Idle-Animation Policy
- **Icons, buttons, badges, topic circles, and mascots remain completely still at rest.**
- Forbidden at rest: pulsing rings (`.map-pulse-halo`, `.splash-ripple`), idle bobbing (`.swipe-cue`), idle breathing/floating on Pet/Empty mascots, or brightness/opacity strobing.
- Motion occurs **only in direct response to user interaction or active playback** (button `:active` depress, petting tap squish + floating heart + wave, answer celebration burst, active TTS speaker wave, brief typing dots inside live chat dialogue).

### 18.3 Illustration Craft & Cohesion Standard
- **Unified Iconography:** Functional UI controls use **Phosphor SVG** (`icons.js`), while educational topic circles (`Материалы`), Pets side buttons (`Магазин` / `Склад`), chat partner avatars, and achievement badges use **cohesive matte cartoon illustrations** with rounded silhouettes, clean alpha transparency, and consistent warm/cobalt color balance — never programmatic multi-circle geometric placeholders.
- **Pets Side Buttons:** Custom studio-illustrated Duolingo-style `shop_icon.png` (cobalt awning boutique) and `storage_icon.png` (caramel treasure chest) rendered at `36×36px` inside `72×68px` tactile matte buttons (`border-radius: 20px`, `4px` bottom lip).

### 18.4 Structured 6-Stage Topic Progression & Live Materials Sync
Every topic in both `ru_en` and `en_ru` follows a strict 6-stage pedagogical arc enforced server-side in `adaptive.py` and surfaced cleanly via a compact single-line 6-dot strip (`.edu-stage-strip`) inside each feed card:
1. **Stage 1 — Новые слова / New Words (`word_intro`):** Vocabulary, transcription, tap-to-reveal translation, pronunciation, contextual example.
2. **Stage 2 — Грамматика / Grammar Rule (`grammar_card`):** Short rule explanation and structural pattern.
3. **Stage 3 — Примеры в контексте / Usage Examples (`grammar_card`, `card_role: "usage_examples"`):** Practical dialogue & sentence usage patterns before testing.
4. **Stage 4 — Простая тренировка / Basic Practice (`two_columns`, `image_guess_mcq`, introductory `standard_quiz`):** Low-friction recognition & matching.
5. **Stage 5 — Интерактивная практика / Interactive Practice (`chat_dialogue`, `sentence_builder`, `image_guess_input`):** Live contextual conversation & active production.
6. **Stage 6 — Итоговая проверка / Final Check (`card_role: "final_check"`):** Topic mastery verification.

**Synchronization Rules:**
- Users always study Stages `1–3` before encountering graded tasks (`4–6`) for a topic.
- Repeated mistakes (`wrong_count >= 2`) automatically resurface the relevant Stage 1/2 teaching refresher plus the struggling task **before** Stage 6.
- Main Feed walks sequentially topic-by-topic (`in_progress` → `needs_review` → recommended `weak_topics` → unlocked `available`) and updates Materials live (`available` → `in_progress` → `completed` when `>= 75%` of graded topic tasks are mastered, advancing Main Feed cleanly to Stage 1 of the next topic).


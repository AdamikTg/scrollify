# Scrollify — Anti-AI-Slop Field Guide

> **Why this file exists:** Most AI-generated mobile apps fail the "three-second glance test" — users immediately sense generic templates, muddy shadows, purple glow gradients, cramped cards, and emoji placeholders.  
> This guide codifies **why seven real flagship iOS apps (Finch, Headspace, Brilliant, Opal, Apple Health, Muse, Duolingo) feel unmistakably human-crafted**, and translates those lessons into hard engineering rules for Scrollify.

---

## 1. Why Flagship Apps Never Look Like AI Slop

| Flagship App | The Secret Behind Its Craft | What AI Slop Usually Gets Wrong Instead | Scrollify Rule |
| :--- | :--- | :--- | :--- |
| **Finch** | **Bounded pet stage (~`38%` height)** + matte pastel flat surfaces + calm iOS wardrobe/detail sheets (`#F3F4F6`/`#F5F8FC`), zero heavy shadows. The pet is a warm character, not a Tamagotchi stat spreadsheet. | Dumping HP/hunger/energy bars, XP counters, glowing neon pedestals, and 4 floating action buttons around a tiny pet image. | Keep Capybara inside a clean bounded `~38%` matte sanctuary with top name, single right Shop pill, and a calm matte wardrobe/storage sheet below. |
| **Headspace** | **`80%+` negative space** on emotional check-ins, tiny confident brand mark, calm dome framing, and respectful paywalls with **zero `"BEST VALUE!"` starbursts** or fake urgency timers. | Filling every pixel with explanatory paragraphs, bright promotional ribbons (`"SAVE 80%!"`), glowing price boxes, and manipulative exit-intent popups. | Give the daily Mood Check-In `80%+` open canvas, soft dome framing, and an unboxed plain-text `Skip` button. Paywall uses 5 honest bullets + two clean rounded buttons (`50 Stars` / `Continue for Free`). |
| **Brilliant** | **Single `1px`-bordered shadow-free exercise card**, strict **1-accent-per-zone** color discipline, and unboxed plain-text secondary actions (`Skip`, `Reset`). | Stacking 3 nested rounded boxes with heavy drop shadows, painting every tag/heading/border in 4 different neon hues, and turning secondary controls into competing filled buttons. | One crisp `1px`-bordered exercise card per feed screen, zero shadow soup, `#557DB5` strictly for interactive focus (all headings/words stay pure `#000000` in light mode), secondary links stay plain text. |
| **Opal** | True `#000000` OLED dark mode, hairline `1px` surface borders (`rgba(255,255,255,0.11)`), crisp `#FFFFFF` primary buttons with `#000000` ink, instant `90ms` pointer-down press scale. | Washed-out `#1E293B` slate dark mode with glowing blue borders and slow `300ms linear` transitions that only fire on `click` release. | Pure `#000000` dark canvas, `#121417`/`#1B1F26` elevated surfaces, solid white CTAs with black text in dark mode, instant `scale(0.97)` on `pointerdown`. |
| **Apple Health** | Calm grouped light canvas (`#F5F8FC` / `#FFFFFF`), `tabular-nums` on every metric, native-feeling inset settings lists with `>` chevrons, strict safe-area discipline. | Jittery proportional digits, mismatched border radii (`6px` next to `24px`), cramped rows under `44px` tall, and bottom elements colliding with iPhone home indicators. | Unified `4px` spacing & radius tokens, `tabular-nums` on all stats/IDs/balances, `>= 44×44px` touch targets, `env(safe-area-inset-*)` + `--tg-viewport-stable-height`. |
| **Muse** | **Floating full-capsule pill navigation** (`9999px`, `64px` tall, `16px` margins, `14px + safe-area` lift), low-chroma active inner capsule (`12%` fill), subtle bottom gradient fade underneath. | Heavy opaque full-bleed bottom bar with 1px generic Lucide stroke icons and zero breathing room or jarring high-chroma active blocks that clash with colorful icons. | Float the `64px` frosted `9999px` capsule `14px + safe-area` above a soft canvas fade, keeping the inner active pill low-chroma (`12%`) so Scrollify's chunky colorful cartoon icons pop cleanly. |
| **Duolingo** | Bespoke rounded character silhouette with unmistakable emotional range, fixed recessed word-bank slots (zero layout shift), joyful spring celebration VFX with rising wave sheet. | Dropping raw OS emojis (`🦉🏆🍊`) inside gray circles, letting word-bank buttons violently reflow when tapped, or flashing bare red `"Wrong"` text with zero teaching value. | 100% bespoke flat-vector art from one locked Capybara bible, fixed recessed ghost slots in Sentence Builder, plain-language error teaching, and crisp scalloped-wave celebration VFX. |

---

## 2. The Ten Instant AI-Slop Tells (Reject Immediately in Code Review)

If any screen exhibits **even one** of these tells, it fails Scrollify's design bar and must be revised before shipping:

1. **Purple / Indigo / Cyan Glow Syndrome:** Any unsolicited violet/lavender/neon-cyan accent, radial gradient glow behind cards, or gradient text fill.
2. **Blue-Washed Copy:** Coloring headings, vocabulary words, quiz prompts, or body paragraphs in `#557DB5`. Light-mode copy is `#000000`; `#557DB5` belongs strictly to buttons, active indicators, and interactive icons.
3. **Russian-Doll Nesting (`box-in-box-in-box`):** More than 2 nested bordered/filled layers (`canvas -> card` is max).
4. **Heavy Drop-Shadow Soup:** `box-shadow` with large blur radii (`> 20px`) or dark opacity (`> 0.12`) on flat cards. Only floating chrome (Muse pill bar, sheets, toasts) carries restrained elevation.
5. **Emoji Artwork:** Any Unicode emoji (`🍊`, `🏆`, `😴`, `📚`, `🧢`) used as a mascot, mood icon, pet shop item, achievement badge, topic circle icon, or tab icon.
6. **Desktop-Shrunk-to-Phone Density:** Tiny `9–10px` body captions, multi-column clutter, dense top header bars crammed above a single feed word, or tap targets smaller than `44×44px`.
7. **Marketing Starbursts & Dark Patterns:** `"BEST VALUE"`, `"LIMITED TIME"`, pulsing badges, fake loading bars (`"Personalizing your curriculum... 47%"`), or blocking Settings when a free limit is reached.
8. **Robotic / Uninterruptible Motion:** `transition: all 0.3s linear`, uninterruptible swipe locks, hard stops at list ends instead of rubber-band resistance, or ignoring `prefers-reduced-motion`.
9. **Layout Shift on Interaction:** Word-bank tiles jumping around in `sentence_builder`, numbers wobbling horizontally when incrementing (missing `tabular-nums`), or images popping in without reserved `aspect-ratio: 1/1`.
10. **Generic Feedback:** Bare `"Неправильно!"` / `"Incorrect"` red banners without explaining *why* in 1–2 friendly plain-language sentences.

---

## 3. Pre-Ship Screen Audit Checklist (Run on Every View)

- [ ] **3-Second Calm Check:** Does the screen have clear visual hierarchy with one unmistakable focal point and generous breathing room?
- [ ] **Token Purity:** Are 100% of colors, font sizes, radii, spacing, and shadows sourced from `--sc-*` tokens in `design-system/tokens.json`?
- [ ] **Light & OLED Dark Parity:** Light mode uses `#F5F8FC` bg + `#000000` text + `#557DB5` primary CTAs; Dark mode uses `#000000` bg + `#FFFFFF` text + `#FFFFFF` primary CTAs with `#000000` ink.
- [ ] **Muse Capsule Clearance:** Does every view clear the floating `64px` Muse capsule (`+14px + safe-area-inset-bottom`) cleanly over the subtle bottom gradient fade?
- [ ] **Feed Top Serenity:** Is the upper zone of the Feed uncluttered (no streak counters, XP tickers, or extra chrome)?
- [ ] **Finch / Headspace / Brilliant Discipline:** Bounded `~38%` pet stage? `80%+` negative space on Mood Check-In? Single `1px`-bordered shadow-free exercise card? Plain-text `Skip` / `Reset` controls?
- [ ] **Zero Layout Shift & Instant Tactile Press:** `pointerdown` compresses `scale(0.97)` in `90ms`, numbers use `tabular-nums`, word-bank uses recessed ghost slots, and `prefers-reduced-motion` smoothly cross-fades.

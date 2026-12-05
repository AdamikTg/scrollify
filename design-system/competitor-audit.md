# Scrollify — Competitive UI/UX Audit & Anti-AI-Slop Standards

> **Scope:** Synthesized from authenticated Mobbin iOS product teardowns (Duolingo, Muse, Opal, Finch, Headspace, Brilliant, Apple Health / iOS native patterns, Drops, Memrise, Babbel, Preply, Quizlet, Ozon achievements) and user-supplied references (`Кружочки` knowledge graph, Duolingo tab bar icons, Duolingo celebration VFX).  
> **Companion Field Guide:** See [`anti-slop-guide.md`](./anti-slop-guide.md) for the full flagship-vs-AI-slop breakdown.

---

## 1. Benchmark Product Teardowns

### 1.1 Duolingo (iOS) — Mascot Warmth, Onboarding Rhythm & Gamified Feedback
* **Splash & Launch Discipline:** Solid signature brand canvas (`#58CC02`), centered expressive mascot icon, clean lowercase geometric wordmark anchored toward the lower third, zero loading bars or marketing taglines. **Scrollify adaptation:** Calm `#F5F8FC` (light) / `#000000` (dark) or `#557DB5` brand splash showcasing the top-down pool-float capybara icon + lowercase `scrollify` wordmark (`Inter 400`), transitioning immediately once `initData` + bootstrap state resolves (zero fake loading timers).
* **Onboarding Mascot Pedestal & Speech Prompt:** One question per screen, mascot positioned above a short speech bubble asking a single direct question, generous negative space, single full-width primary CTA pinned safely above the home indicator. **Scrollify adaptation:** 3 crisp sequential onboarding screens (Interface Language -> Age Category -> Current Level with 4 explanatory sub-captions) accompanied by the capybara subtly shifting pose/emotion (`curious` -> `happy` -> `content`).
* **Sentence Builder / Word-Bank Stability:** Selected word chips move into upper answer lines while vacated tiles remain as **fixed recessed slot outlines** (`1px` subtle fill/stroke ghost wells) in the bank below. This guarantees **zero layout shift** and preserves spatial muscle memory when users undo a tap.
* **Celebration VFX & Feedback Wave Sheet (User Reference):**
  * On correct answers / streaks, chosen chips shift to crisp success tint (`#E6F7EA` fill + `#2EA043` border).
  * Radiating warm gold/amber geometric lightning arcs and small rounded square/diamond confetti sparks burst outward cleanly for ~550ms without obscuring the continue CTA.
  * Bold white outlined sticker display typography (`ОТЛИЧНО!` / `PERFECT!` / `БЕЗУПРЕЧНО!`) framed with warm orange stroke (`#F08A24`) pops with spring overshoot (`damping 0.78, response 0.38s`).
  * A soft rising scalloped/cloud-wave feedback sheet glides upward from the bottom edge carrying the status icon, concise praise or plain-language error explanation, and full-width `Continue` button.
* **Chunky Cartoon Flat-Vector Tab Icons (User Reference, Paired with Muse Capsule):**
  * Distinct, colorful, rounded flat-vector icons (`26px`) immediately recognizable at a glance — far warmer than sterile 1px monochrome wireframes.
  * Rather than pinning them inside a heavy full-width docked bar, Scrollify mounts these chunky cartoon icons inside the **Muse floating full-capsule pill bar** (Section 1.2) with a low-chroma inner `9999px` active capsule (`rgba(85,125,181,0.12)` light / `rgba(255,255,255,0.12)` dark) and crisp `10.5px` single-word labels underneath (`Лента`, `Материалы`, `Питомцы`, `Сохранённое`, `Профиль`).

### 1.2 Muse (iOS) — Floating Full-Capsule Pill Tab Bar (EXPLICIT USER DIRECTION)
* **Floating Island Geometry:** Full-capsule pill (`border-radius: 9999px`), inset `16px` from left/right screen edges, hovering `14px + env(safe-area-inset-bottom)` above the bottom viewport edge over a subtle bottom canvas gradient fade.
* **Outer Chrome Discipline:** Compact `64px` outer height (`padding: 4px 6px`), crisp translucent glass (`rgba(255,255,255,0.90)` light / `rgba(22,24,29,0.90)` dark + `backdrop-filter: blur(16px)`), whisper-thin `1px` edge (`rgba(0,0,0,0.06)` light / `rgba(255,255,255,0.10)` dark), and restrained ambient elevation (`0 4px 16px rgba(0,0,0,0.06)`).
* **Low-Chroma Inner Active Capsule:** 5 equal slots where the selected tab sits inside a soft full-pill (`9999px`) inner highlight (`rgba(85,125,181,0.12)` light / `rgba(255,255,255,0.12)` dark) — deliberately low saturation so the colorful cartoon icons remain the undisputed visual focal point while inactive icons soften slightly.

### 1.3 Finch, Headspace & Brilliant (iOS) — Restraint, Bounded Stages & Focus
* **Finch (iOS) — Virtual Pet Composition:**
  * **Bounded Pet Stage (`~38%` viewport height):** The virtual pet lives inside a calm, clearly bounded hero sanctuary (~`38%` of viewport height) rather than floating loose in a cluttered telemetry dashboard.
  * **Matte Pastel Surfaces & Calm Sheets:** Matte flat pastel tones with zero heavy drop shadows; wardrobe, shop, and item-detail flows open in serene iOS-style sheets (`#F3F4F6` / `#F5F8FC` light; `#121417` dark). **Scrollify adaptation:** Pets screen gives the Capybara a clean bounded ~38% stage with top name header, right shop pill, and calm wardrobe/storage sheet below.
* **Headspace (iOS) — Calm Emotional Check-Ins & Honest Paywalls:**
  * **`80%+` Negative Space on Mood Check-In:** Daily mood check-in gives each mood illustration generous calm breathing room (`80%+` open canvas), a tiny confident brand anchor at top, and soft dome/arch framing — zero visual stress.
  * **Zero Manipulative Paywall Starbursts:** No fake `"BEST VALUE!"` starburst badges, no pulsing countdown timers, no aggressive discount strikethroughs. **Scrollify adaptation:** Paywall presents the inviting Capybara, 5 transparent benefits, and two calm equal-width rounded buttons (`50 Stars` / `Continue for Free`).
* **Brilliant (iOS) — Single-Card Learning Focus:**
  * **One `1px`-Bordered Shadow-Free Exercise Card:** Exercises sit inside a single crisp `1px`-bordered card with zero heavy box-shadows.
  * **1-Accent-Per-Zone Restraint:** Only one interactive accent color (`#557DB5`) governs a zone at a time; secondary utility controls (`Skip`, `Reset`, `Пропустить`) stay unboxed plain-text links so primary answers and CTAs stand out effortlessly.

### 1.4 Opal (iOS) — Dark Mode Restraint, Tactile Micro-Interaction & Negative Space
* **True OLED Black & Quiet Surfaces:** Uses pure `#000000` background with elevated `#121417`–`#1B1F26` cards separated by crisp `1px` `rgba(255,255,255,0.10–0.12)` inner hairlines instead of muddy grey drop shadows.
* **High-Contrast CTA Inversion:** In dark mode, primary actions stand out effortlessly as solid `#FFFFFF` buttons with `#000000` ink — matching Scrollify's explicit dark-mode requirement.
* **Micro-Interaction Polish:** Instant `pointerdown` compression (`scale(0.97)` in `90ms`), smooth spring settles without rubbery wobble on non-gestural sheets, calm uppercase/tabular micro-labels for status metadata, and ultra-clean top headers free of cluttering badges or counters. **Scrollify adaptation:** The Feed card leaves the top area deliberately clean and open (no noisy counters, streak bars, or header chrome competing with the word).

### 1.5 Apple Health & Native iOS — Calm Light Grouped Canvas, Lists & Safe-Area Mastery
* **Light Grouped Canvas:** Crisp pure white (`#FFFFFF`) `16px`–`20px` rounded surfaces resting cleanly on a soft tinted light canvas (`#F5F8FC` in Scrollify), separated by subtle hairlines (`rgba(0,0,0,0.08)`) and generous `16px`–`20px` section padding rather than heavy box shadows.
* **Tabular Data & Settings Hierarchy:** All counters, XP numbers, skill percentages, and the 7-digit permanent Scrollify ID use `font-variant-numeric: tabular-nums` so numbers never jitter when updating. Settings live in cleanly grouped inset rows with subtle dividers, native toggle switches, and `>` disclosure chevrons.
* **Translucent Floating Chrome & Safe Areas:** Bottom bar uses frosted `backdrop-filter: blur(20px) saturate(180%)` with automatic `env(safe-area-inset-bottom)` padding and Telegram WebApp viewport height variables (`--tg-viewport-stable-height`) so gesture bars and home indicators never overlap tap targets.

### 1.6 Language-Learning Peers (Drops, Memrise, Babbel, Preply, Quizlet — iOS)
| App | Pattern Borrowed for Scrollify | Concrete Spec |
| :--- | :--- | :--- |
| **Drops** | Full-pill / soft-rounded stacked survey options & ultra-thin progress bar | `12px` vertical stack gap between option pills; `4px` rounded progress track (`#EDF3FA` / `#1B1F26`) with `#557DB5` fill for onboarding & 10-question diagnostic. |
| **Memrise** | Progressive inline reveal & strong typographic contrast | Word Intro cards display large pure-black target word (`36–40px`) above a gently blurred translation (`filter: blur(8px)`) that smoothly unblurs (`260ms`) on tap without modal jumps. |
| **Babbel** | Calm editorial card rhythm & minimal cognitive load per screen | One primary task or concept per full-screen vertical feed card; plain-language mistake explanations limited to 1–2 concise sentences. |
| **Preply** | Unmistakable selected-state contrast | Active quiz/onboarding choices switch cleanly to a `2px solid #557DB5` border + `rgba(85,125,181,0.12)` tinted fill (dark mode: crisp `#FFFFFF` border/fill shift), ensuring zero ambiguity. |
| **Quizlet** | Dual-segment mastery tracking & soft-tinted inputs | Mastery bars distinguish `mastered` (`#2EA043` / `#557DB5`) from `in-progress` (`rgba(85,125,181,0.35)`) using tabular counts (`12 / 20`); Image Guess text inputs use calm `#EDF3FA` (light) / `#1B1F26` (dark) inset fields with crisp focus rings. |

### 1.7 Ozon & Duolingo — Achievement Craft
* **Illustrated Collector Badges (Zero Emojis):** Every achievement is a custom full-color flat-vector badge with clear silhouette, distinct object metaphor, and cohesive brand palette (inspired by Ozon's clean playful collectible cards and Duolingo's crisp badge framing).
* **Clear Locked vs. Unlocked States:** Locked achievements appear softly desaturated (`grayscale(100%) opacity(0.42)`) inside a quiet surface tile with a subtle progress indicator (`4 / 10`), transforming into crisp full color + `#557DB5` / warm gold rim sheen + non-blocking top spring toast upon unlock.

### 1.8 User's "Кружочки" Reference — 3-Tier Radial Constellation Knowledge Graph
* **Visual Structure (from user reference `media_1796397782963_c2323fe7.jpg`):**
  * **Tier 0 (Central Core Hub):** One large anchor circle (`92px` diameter) representing the active language direction (`Английский` / `Русский`).
  * **Tier 1 (Primary Topic Hubs):** 6 medium circles (`72px` diameter) evenly distributed at `radius_factor: 0.48` (`Family`, `Appearance`, `Daily Life`, `Food`, `Travel`, `Core Grammar`), linked to the core by crisp thin straight `1.5px` vector spokes.
  * **Tier 2 (Subtopic Satellites):** 10 smaller circles (`56px` diameter) radiating outward at `radius_factor: 0.90` from their parent Tier-1 hub via clean straight connectors (`Friends`, `Personality`, `Clothing`, `Objects`, `Materials`, `Cafes & Cooking`, `Transport & City`, `Trips & Stays`, `Tenses & Verbs`, `Modals & Clauses`).
* **Spatial Calm & Interaction:** Generous breathing room between nodes prevents label collisions; smooth 1:1 pan and pinch/button zoom (`0.75x`–`1.65x`) with rubber-band edge resistance and tap-to-open topic feed. Never falls back to a boring vertical lesson list.

---

## 2. Anti-AI-Slop Checklist (What Flagship Apps NEVER Do vs. AI Slop)

Synthesized from `apple-design`, `minimalist-ui`, `design-taste-frontend`, and `imagegen-frontend-mobile`, filtered strictly for a **native-feeling mobile educational app** (never importing marketing-website patterns into the app):

| # | AI-Slop Antipattern (STRICTLY FORBIDDEN) | Scrollify Flagship Standard (MANDATORY) |
| :--- | :--- | :--- |
| **1** | **Neon purple / indigo / cyan "AI startup" gradients** (`#7C3AED -> #3B82F6` glows, violet tints, rainbow borders). | Calm, grounded `#557DB5` primary accent on crisp `#F5F8FC` (light) and pure `#000000` (dark). Warm capybara caramel (`#C68B59`) and citrus orange (`#F08A24`) reserved strictly for mascot/rewards. |
| **2** | **Blue-washed text everywhere** (coloring headings, body copy, and prompt sentences in the brand accent). | Pure `#000000` for all headings, task words, and primary body text in light mode (`#FFFFFF` in dark mode). `#557DB5` is strictly for interactive buttons, active indicators, and action icons. |
| **3** | **Drop-shadow soup & box-in-box-in-box nesting** (3+ nested rounded cards with murky grey `box-shadow: 0 20px 50px`). | Maximum **2 surface layers** (`canvas -> card`). Separation via crisp `1px` hairlines (`rgba(0,0,0,0.08)` / `rgba(255,255,255,0.11)`) and subtle tonal lift — near-zero ambient shadow. |
| **4** | **Emoji placeholders for brand art, achievements, moods, or pet items** (`🍊🏆😴🧢` dropped into UI boxes). | 100% bespoke flat-vector illustrations generated from one locked visual bible (capybara stages, emotions, moods, 11 shop items, 8 achievements, 5 tab icons, 16 topic/vocabulary illustrations). |
| **5** | **Generic 1px monochrome stroke tab icons** when the brand promises Duolingo-grade warmth, OR heavy opaque edge-to-edge bars with unlabeled mystery icons. | **Muse floating full-capsule pill bar** (`9999px`, `64px` tall, `16px` side margins, `14px + safe-area` lift) housing chunky colorful cartoon flat-vector icons (`26px`), a low-chroma `9999px` inner active pill, and crisp `10.5px` single-word labels underneath. |
| **6** | **Shrunk desktop website inside a phone frame** (tiny `10px` captions, cluttered navbars, multi-column dense grids, hover-only interactions). | True mobile-first proportions: minimum `44×44px` tap targets, single-column focus cards, thumb-zone primary controls, swipe-first TikTok vertical feed mechanics. |
| **7** | **Wall-of-text onboarding & robotic "Incorrect!" red flashes.** | One focused prompt per onboarding screen; plain-language 1–2 sentence error explanations teaching *why* the answer works, never just flashing red text. |
| **8** | **Artificial splash timers & fake "Generating your personal plan..." spinners.** | Real network/hydration readiness only. Instant optimistic visual response (`pointerdown` press in `90ms`), calm skeleton shimmers only when a genuine fetch exceeds `180ms`. |
| **9** | **Linear / robotic CSS easing (`transition: all 0.3s linear`) & uninterruptible gesture locks.** | Apple WWDC Fluid Interfaces spring physics (`damping 1.0, response 0.35s` default; `damping 0.78, response 0.38s` for flicks/celebrations), 1:1 pointer tracking, velocity handoff, momentum projection, and full `prefers-reduced-motion` cross-fade compliance. |
| **10** | **Cluttered top feed chrome** (XP tickers, coin counters, streak pills, and lesson titles stacked above a vocabulary word). | Feed top zone stays deliberately calm and open (`промпт.md` requirement). Stats live in Profile; Oranges live in Pets/Shop; daily limits surface softly only when reached without blocking Settings. |
| **11** | **Punitive pet guilt mechanics** (dying pet, lost stages, deleted items, aggressive paywall traps). | Gentle sleepy/sad expression after `36h`/`96h` away, zero permanent loss; free limits respect user agency and never delete saved items or pet progress upon subscription expiry. |

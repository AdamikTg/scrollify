import { api, haptic } from "../api.js?v=1796738671";
import { playAnswerSfx, playTapPop, speakText } from "../audio.js?v=1796738671";
import { attachSafeImgFallback, CARD_ACTION_ICONS, cardIllustrationUrl, phIcon } from "../icons.js?v=1796738671";
import { clearVFX, escapeHtml, showToast, triggerAnswerVFX } from "../vfx.js?v=1796738671";

/**
 * TikTok-Style 60fps Vertical Snap Educational Feed
 * - Pointer Events 1:1 tracking with Apple WWDC momentum projection & rubber-banding
 * - Only COMPLETED card transitions increment the swipe counter (accidental micro-drags snap back!)
 * - Supports all 8 reusable educational templates without per-task custom components
 * - 3 minimalist #557DB5 bottom icons in exact order: 1. Audio, 2. 3-stage Hint, 3. Save
 */
export async function renderFeedScreen({
  container,
  state,
  t,
  signal = undefined,
  isStale = null,
  initialFeedData = null,
  topicId = null,
  customCards = null,
  headerLabel = null,
  onCloseSubfeed = null,
  onOpenPaywall,
  onLimitsUpdated,
}) {
  clearVFX();

  let cards = customCards;
  let currentIndex = 0;
  let easingActive = false;

  if (!cards) {
    const data = initialFeedData || (await api.getFeed(topicId, 36, { signal }));
    if (isStale?.()) return () => {};
    cards = data.cards || [];
    currentIndex = topicId ? 0 : Math.min(data.resume_index || 0, Math.max(0, cards.length - 1));
    easingActive = Boolean(data.easing_active);
    if (data.limits) onLimitsUpdated?.(data.limits);
  }
  if (isStale?.()) return () => {};

  if (!cards.length) {
    container.innerHTML = `
      <div class="empty-state-box">
        <img src="./assets/mascot/capybara_sad_limit.png" alt="Capybara" class="sad-mascot-img" data-safe-mascot />
        <p style="color:var(--text-secondary)">Нет доступных карточек</p>
      </div>`;
    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    return () => {};
  }

  const targetLang = state.bootstrap.user.direction === "ru_en" ? "en" : "ru";

  container.innerHTML = `
    ${
      headerLabel
        ? `<div class="subfeed-bar">
             <button type="button" class="subfeed-pill" data-subfeed-back style="display:inline-flex;align-items:center;gap:6px">${phIcon("arrowLeft")}<span>${escapeHtml(headerLabel)}</span></button>
             <div style="display:flex;align-items:center;gap:6px;pointer-events:auto">
               <button type="button" class="subfeed-pill" style="padding:0 10px" data-subfeed-prev aria-label="Предыдущая">↑</button>
               <span class="subfeed-pill tabular" data-subfeed-counter>${currentIndex + 1}/${cards.length}</span>
               <button type="button" class="subfeed-pill" style="padding:0 10px" data-subfeed-next aria-label="Следующая">↓</button>
             </div>
           </div>`
        : ""
    }
    <div class="feed-viewport ${headerLabel ? "is-subfeed" : ""}" id="feed-viewport">
      <div class="feed-track" id="feed-track"></div>
      ${currentIndex === 0 && cards.length > 1 ? `<div class="swipe-cue" id="swipe-cue">↑ ${t("swipe_hint")}</div>` : ""}
    </div>
  `;

  container.querySelector("[data-subfeed-back]")?.addEventListener("click", () => {
    clearVFX();
    onCloseSubfeed?.();
  });
  container.querySelector("[data-subfeed-prev]")?.addEventListener("click", () => transitionTo(currentIndex - 1));
  container.querySelector("[data-subfeed-next]")?.addEventListener("click", () => transitionTo(currentIndex + 1));

  const viewport = container.querySelector("#feed-viewport");
  const track = container.querySelector("#feed-track");
  const counterEl = container.querySelector("[data-subfeed-counter]");

  const TEACHING_FORMATS = new Set([
    "grammar_card",
    "grammar_rule",
    "grammar_intro",
    "fact",
    "situation",
    "example_usage",
  ]);
  const completedCardIds = new Set();
  (cards || []).forEach((c) => {
    if (c.is_mastered || (TEACHING_FORMATS.has(c.format) && Number(c.attempts_count || 0) > 0)) {
      completedCardIds.add(c.id);
    }
  });

  function cardThemeFor(fmt) {
    if (fmt === "word_intro") return "word";
    if (fmt === "grammar_card") return "grammar";
    if (fmt === "chat_dialogue") return "chat";
    if (fmt === "image_guess_mcq" || fmt === "image_guess_input") return "image";
    if (fmt === "two_columns") return "pairs";
    if (fmt === "sentence_builder") return "builder";
    return "quiz";
  }

  function mountSlide(card, idx) {
    const slide = document.createElement("section");
    slide.className = "feed-slide";
    slide.dataset.index = String(idx);
    slide.dataset.cardId = card.id;
    slide.dataset.cardTheme = cardThemeFor(card.format);
    slide.innerHTML = buildCardMarkup(card, t, easingActive);
    if (idx > currentIndex + 1) {
      slide.querySelectorAll("img").forEach((im) => {
        im.setAttribute("loading", "lazy");
        im.setAttribute("decoding", "async");
      });
    }
    track.appendChild(slide);
    wireCardInteractions(slide, card, {
      t,
      targetLang,
      state,
      onCompleted: () => completedCardIds.add(card.id),
      onNext: () => transitionTo(currentIndex + 1),
      onOpenPaywall,
      onLimitsUpdated,
    });
  }

  cards.forEach((card, idx) => mountSlide(card, idx));

  let extending = false;
  async function maybeLoadMoreCards() {
    if (extending || customCards || currentIndex < cards.length - 5) return;
    extending = true;
    try {
      const more = await api.getFeed(topicId, 60, { signal });
      if (isStale?.()) return;
      const recentIds = new Set(cards.slice(-18).map((c) => c.id));
      let extras = (more.cards || []).filter((c) => !recentIds.has(c.id));
      if (!extras.length && more.cards?.length) {
        // Infinite discovery & spaced review loop: cycle fresh adaptive review mix!
        extras = more.cards.slice(0, 12);
      }
      extras.forEach((c) => {
        const idx = cards.length;
        cards.push(c);
        mountSlide(c, idx);
      });
    } catch {
      // retry on next swipe
    } finally {
      extending = false;
    }
  }

  function slideHeight() {
    return viewport.clientHeight || window.innerHeight;
  }

  function applyTranslate(yPx, animate = false) {
    track.style.transition = animate ? "transform 360ms cubic-bezier(0.22, 1, 0.36, 1)" : "none";
    track.style.transform = `translate3d(0, ${yPx}px, 0)`;
  }

  applyTranslate(-currentIndex * slideHeight(), false);

  async function transitionTo(nextIndex) {
    const clamped = Math.max(0, Math.min(cards.length - 1, nextIndex));
    if (clamped === currentIndex) {
      applyTranslate(-currentIndex * slideHeight(), true);
      return;
    }

    // Check & record completed card transition on server — Feed swiping is ALWAYS FREE
    // (learners can swipe forward or backward past any card at any time, even unsolved!).
    const fromCard = cards[currentIndex];
    const toCard = cards[clamped];

    if (!customCards) {
      try {
        const res = await api.recordSwipe({
          from_material_id: fromCard?.id || null,
          to_material_id: toCard.id,
          position_index: clamped,
          direction_delta: clamped > currentIndex ? 1 : -1,
        });
        if (res.limits) onLimitsUpdated?.(res.limits);
        if (res.new_achievements?.length) {
          res.new_achievements.forEach((a) =>
            showToast({
              title: `${t("ach_unlocked")} ${state.bootstrap.user.ui_language === "ru" ? a.title_ru : a.title_en}`,
              subtitle: state.bootstrap.user.ui_language === "ru" ? a.description_ru : a.description_en,
              icon: a.image,
            })
          );
        }
        if (!res.allowed && res.limit_reached) {
          // Snap back gently & show non-blocking limit modal (settings & profile remain accessible!)
          applyTranslate(-currentIndex * slideHeight(), true);
          showLimitModal({
            title: t("limit_swipes_title"),
            desc: t("limit_swipes_desc"),
            t,
            onOpenPaywall,
          });
          return;
        }
      } catch {
        // Offline resilient fallback: still allow moving smoothly
      }
    }

    clearVFX();
    currentIndex = clamped;
    haptic("selection");
    applyTranslate(-currentIndex * slideHeight(), true);
    if (counterEl) counterEl.textContent = `${currentIndex + 1}/${cards.length}`;
    const cue = container.querySelector("#swipe-cue");
    if (cue && currentIndex > 0) cue.remove();
    maybeLoadMoreCards();
  }

  // ---- Apple Fluid Interfaces Pointer Events Swipe Physics ----
  let dragging = false;
  let startY = 0;
  let startX = 0;
  let currentDy = 0;
  let lockedAxis = null;
  let velocityHistory = [];

  function rubberband(overshoot, dim) {
    return (overshoot * dim * 0.42) / (dim + 0.42 * Math.abs(overshoot));
  }

  let suppressNextClick = false;

  function onPointerDown(e) {
    if (e.target.closest("input, textarea")) return;
    dragging = true;
    suppressNextClick = false;
    startY = e.clientY;
    startX = e.clientX;
    currentDy = 0;
    lockedAxis = null;
    velocityHistory = [{ y: e.clientY, t: performance.now() }];
  }

  function onPointerMove(e) {
    if (!dragging) return;
    const dx = e.clientX - startX;
    const dy = e.clientY - startY;

    if (!lockedAxis) {
      if (Math.abs(dy) < 14 && Math.abs(dx) < 14) return;
      lockedAxis = Math.abs(dy) >= Math.abs(dx) ? "y" : "x";
    }
    if (lockedAxis !== "y") return;
    suppressNextClick = true;

    currentDy = dy;
    const h = slideHeight();
    const now = performance.now();
    velocityHistory.push({ y: e.clientY, t: now });
    if (velocityHistory.length > 5) velocityHistory.shift();

    let offset = dy;
    if ((currentIndex === 0 && dy > 0) || (currentIndex === cards.length - 1 && dy < 0)) {
      offset = rubberband(dy, h);
    }
    applyTranslate(-currentIndex * h + offset, false);
  }

  function onPointerUp() {
    if (!dragging) return;
    dragging = false;
    if (lockedAxis !== "y") return;

    const h = slideHeight();
    let velocity = 0; // px/s
    if (velocityHistory.length >= 2) {
      const first = velocityHistory[0];
      const last = velocityHistory[velocityHistory.length - 1];
      const dt = Math.max(1, last.t - first.t);
      velocity = ((last.y - first.y) / dt) * 1000;
    }

    // Apple momentum projection: small crisp flick commits cleanly, tiny tap/slip snaps back!
    const projected = currentDy + (velocity / 1000) * (0.994 / (1 - 0.994)) * 0.16;
    const threshold = Math.min(92, h * 0.16);

    if (projected < -threshold && currentIndex < cards.length - 1) {
      transitionTo(currentIndex + 1);
    } else if (projected > threshold && currentIndex > 0) {
      transitionTo(currentIndex - 1);
    } else {
      // Accidental gesture that did NOT change cards — snaps back, does NOT count as a swipe!
      applyTranslate(-currentIndex * h, true);
    }
  }

  // Wheel & Keyboard support for desktop browser testing
  let wheelLock = false;
  function onWheel(e) {
    if (wheelLock || Math.abs(e.deltaY) < 28) return;
    wheelLock = true;
    if (e.deltaY > 0) transitionTo(currentIndex + 1);
    else transitionTo(currentIndex - 1);
    setTimeout(() => (wheelLock = false), 380);
  }

  function onKeyDown(e) {
    if (e.target.closest("input, textarea")) return;
    if (e.key === "ArrowDown" || e.key === "PageDown") transitionTo(currentIndex + 1);
    if (e.key === "ArrowUp" || e.key === "PageUp") transitionTo(currentIndex - 1);
  }

  function onResize() {
    applyTranslate(-currentIndex * slideHeight(), false);
  }

  function onClickCapture(e) {
    if (suppressNextClick) {
      e.stopPropagation();
      e.preventDefault();
      suppressNextClick = false;
    }
  }

  viewport.addEventListener("pointerdown", onPointerDown);
  viewport.addEventListener("click", onClickCapture, true);
  window.addEventListener("pointermove", onPointerMove);
  window.addEventListener("pointerup", onPointerUp);
  viewport.addEventListener("wheel", onWheel, { passive: true });
  window.addEventListener("keydown", onKeyDown);
  window.addEventListener("resize", onResize);

  return () => {
    viewport.removeEventListener("pointerdown", onPointerDown);
    viewport.removeEventListener("click", onClickCapture, true);
    window.removeEventListener("pointermove", onPointerMove);
    window.removeEventListener("pointerup", onPointerUp);
    viewport.removeEventListener("wheel", onWheel);
    window.removeEventListener("keydown", onKeyDown);
    window.removeEventListener("resize", onResize);
  };
}

function buildActionIconsHtml(card) {
  return `
    <div class="card-actions">
      <button type="button" class="card-action-btn" data-act-audio aria-label="Озвучить" ${!card.tts_text ? "disabled" : ""}>
        ${CARD_ACTION_ICONS.audio}
      </button>
      <button type="button" class="card-action-btn" data-act-hint aria-label="Подсказка">
        ${CARD_ACTION_ICONS.hint}
        <span class="hint-stage-dots">
          <span class="hint-dot" data-dot="1"></span>
          <span class="hint-dot" data-dot="2"></span>
          <span class="hint-dot" data-dot="3"></span>
        </span>
      </button>
      <button type="button" class="card-action-btn ${card.is_saved ? "is-active" : ""}" data-act-save aria-label="Сохранить">
        ${card.is_saved ? CARD_ACTION_ICONS.saveFilled : CARD_ACTION_ICONS.save}
      </button>
    </div>
    <div class="hint-drawer hidden" data-hint-drawer>
      <div class="hint-drawer-head"><span data-hint-label></span></div>
      <div class="hint-drawer-body" data-hint-body></div>
    </div>
  `;
}

function buildStageStripHtml() {
  // Removed per user request (clean infinite Feed without top "Шаг 1/6" strip/dots!)
  return "";
}

function buildCardMarkup(card, t, easingActive) {
  const fmt = card.format;
  const isRu = document.documentElement.getAttribute("lang") !== "en";

  // Format 1: Interactive New Word Discovery (Duolingo-inspired colorful 3D hero + floating zero-shift peek!)
  if (fmt === "word_intro") {
    const opts = card.choice_options || [];
    if (opts.length >= 2) {
      return `
        <div class="edu-card edu-card--word">
          <div class="sc-word-hero-panel">
            <div class="sc-hero-top-row">
              <span class="duo-new-word-badge">${phIcon("sparkle")}<span>${isRu ? "НОВОЕ СЛОВО" : "NEW WORD"}</span></span>
              <img src="./assets/mascot/capybara_wave.png" alt="" width="40" height="40" class="sc-hero-mini-capy" data-safe-mascot />
            </div>
            <div class="sc-word-head">
              <div class="sc-word-inline-bar">
                <button
                  type="button"
                  class="sc-inline-audio-3d"
                  data-word-audio
                  aria-label="${isRu ? "Озвучить слово" : "Play pronunciation"}"
                >
                  ${phIcon("speakerHigh")}
                </button>
                <button
                  type="button"
                  class="sc-word-peek-trigger"
                  data-peek-word
                  aria-label="${isRu ? "Нажми, чтобы подсмотреть значение" : "Tap to peek meaning"}"
                >
                  <span class="word-hero sc-dotted-hero">${escapeHtml(card.target_text)}</span>
                </button>
              </div>
              ${card.transcription ? `<div class="word-transcription">${escapeHtml(card.transcription)}</div>` : ""}
              <div class="sc-peek-pop hidden" data-peek-pop role="status" aria-live="polite"></div>
            </div>
          </div>

          <div class="sc-word-prompt">${isRu ? "Выбери верное значение слова" : "Choose the right meaning"}</div>

          <div class="option-stack sc-choice-group" role="group" aria-label="${isRu ? "Варианты перевода" : "Translation options"}">
            ${opts
              .map(
                (opt, idx) => `
              <button type="button" class="choice-card sc-opt-card" data-mcq-opt="${idx}">
                <span class="sc-opt-key">${idx + 1}</span>
                <span class="choice-title">${escapeHtml(opt)}</span>
              </button>`
              )
              .join("")}
          </div>

          <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
          ${buildActionIconsHtml(card)}
        </div>
      `;
    }
    return `
      <div class="edu-card edu-card--word">
        <div class="word-hero">${escapeHtml(card.target_text)}</div>
        ${card.transcription ? `<div class="word-transcription">${escapeHtml(card.transcription)}</div>` : ""}
        <button type="button" class="word-translation-wrap" data-reveal-wrap>
          <span class="word-translation">${escapeHtml(card.translation)}</span>
          <span class="word-reveal-cue">${t("tap_to_reveal")}</span>
        </button>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 2: Interactive Grammar Pattern Sandbox (Zero dry text tables!)
  if (fmt === "grammar_card") {
    const items = card.sandbox_items || [];
    const firstItem = items[0] || { example_en: card.pattern || "", example_ru: card.summary || "", tts_text: card.pattern || "" };
    return `
      <div class="edu-card sc-sandbox-card">
        <h2 class="task-question" style="margin-bottom:6px">${escapeHtml(card.rule_title)}</h2>
        <p class="sc-sandbox-sub">${isRu ? "Нажимай на плашки ниже, чтобы увидеть и услышать, как работает фраза:" : "Tap the chips below to see and hear the pattern in action:"}</p>

        ${
          items.length
            ? `
          <div class="sc-toggle-group" role="group" aria-label="${isRu ? "Примеры паттерна" : "Pattern examples"}">
            ${items
              .map(
                (it, i) => `
              <button type="button" class="sc-toggle-chip ${i === 0 ? "is-active is-explored" : ""}" data-sb-chip="${i}">
                ${escapeHtml(it.chip_label)}
              </button>`
              )
              .join("")}
          </div>

          <div class="sc-sandbox-stage" data-sb-stage>
            <div class="sc-sandbox-en" data-sb-en>${escapeHtml(firstItem.example_en)}</div>
            <div class="sc-sandbox-ru" data-sb-ru>${escapeHtml(firstItem.example_ru)}</div>
            <button type="button" class="sc-mini-audio" data-sb-audio="${escapeHtml(firstItem.tts_text || firstItem.example_en)}" aria-label="${isRu ? "Озвучить фразу" : "Play audio"}">
              ${phIcon("speakerHigh")}
            </button>
          </div>
        `
            : `<div class="grammar-pattern">${escapeHtml(card.pattern || card.summary || "")}</div>`
        }

        <button type="button" class="btn btn-primary btn-full" style="margin-top:14px;min-height:48px" data-study-done ${items.length > 1 ? "disabled" : ""}>
          ${items.length > 1 ? (isRu ? "Нажми на плашку выше, чтобы продолжить" : "Tap a chip above to continue") : (isRu ? "ДАЛЕЕ" : "CONTINUE")}
        </button>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 3: Chat Dialogue (Frameless live messenger hero + clean reply buttons, no step strip!)
  if (fmt === "chat_dialogue") {
    const msgs = card.messages || [];
    const speakerName = msgs[0]?.name || (isRu ? "Собеседник" : "Friend");
    const avatarKey = card.speaker_avatar || "avatar_1";
    const avatarSrc = `./assets/avatars/${avatarKey}.png`;
    const statusOnline = isRu ? "в сети" : "online";
    return `
      <div class="edu-card edu-card--chat">
        <div class="chat-header">
          <div class="chat-partner-meta">
            <div class="chat-avatar-wrap" data-chat-avatar>
              <img src="${avatarSrc}" alt="${escapeHtml(speakerName)}" width="40" height="40" class="chat-avatar-img" data-safe-avatar />
              <span class="chat-online-dot" aria-hidden="true"></span>
            </div>
            <div class="chat-partner-info">
              <div class="chat-partner-name">${escapeHtml(speakerName)}</div>
              <div class="chat-partner-status" data-chat-status>${statusOnline}</div>
            </div>
          </div>
        </div>

        <div class="chat-thread" data-chat-thread>
          ${msgs
            .map((m, i) => {
              const isLast = i === msgs.length - 1;
              return `
            <div class="chat-row chat-row--incoming ${isLast ? "has-avatar" : "is-grouped"}" style="--msg-delay:${i * 90}ms">
              ${isLast ? `<img src="${avatarSrc}" alt="" width="28" height="28" class="chat-mini-avatar" data-safe-avatar />` : `<span class="chat-avatar-spacer" aria-hidden="true"></span>`}
              <div class="chat-bubble chat-bubble--incoming">
                <div class="chat-bubble-text">${escapeHtml(m.text)}</div>
                ${m.translation ? `<div class="chat-bubble-trans">${escapeHtml(m.translation)}</div>` : ""}
              </div>
            </div>`;
            })
            .join("")}
        </div>

        <div class="chat-reply-dock">
          <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
          <div class="chat-options" data-chat-options>
            ${(card.options || [])
              .map(
                (opt, idx) => `
              <button type="button" class="chat-opt-btn" data-mcq-opt="${idx}">
                <span class="chat-opt-label">${escapeHtml(opt)}</span>
              </button>`
              )
              .join("")}
          </div>
          ${buildActionIconsHtml(card)}
        </div>
      </div>
    `;
  }

  // Format 4: Two Columns Matching
  if (fmt === "two_columns") {
    const pairs = card.pairs || [];
    const lefts = pairs.map((p, i) => ({ text: p.left, idx: i }));
    const rights = pairs
      .map((p, i) => ({ text: p.right, idx: i }))
      .sort((a, b) => ((a.idx * 7 + 3) % 11) - ((b.idx * 7 + 3) % 11));
    return `
      <div class="edu-card">
        <h2 class="task-question" style="margin-bottom:14px">${escapeHtml(card.prompt_title || (isRu ? "Соедини пары" : "Match pairs"))}</h2>
        <div class="match-grid">
          <div class="match-col">
            ${lefts
              .map((l) => `<button type="button" class="match-chip" data-match-left="${l.idx}">${escapeHtml(l.text)}</button>`)
              .join("")}
          </div>
          <div class="match-col">
            ${rights
              .map((r) => `<button type="button" class="match-chip" data-match-right="${r.idx}">${escapeHtml(r.text)}</button>`)
              .join("")}
          </div>
        </div>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 5: Guess by Image — MCQ
  if (fmt === "image_guess_mcq") {
    return `
      <div class="edu-card">
        <h2 class="task-question" style="margin-bottom:12px">${escapeHtml(card.prompt_title || "")}</h2>
        <div class="guess-art-box">
          <img class="guess-art-img" width="160" height="160" src="${cardIllustrationUrl(card.image_key)}" alt="" data-card-art="${card.image_key}" />
        </div>
        <div class="option-grid-2" style="margin-bottom:4px">
          ${(card.options || [])
            .map(
              (opt, idx) => `
            <button type="button" class="choice-card sc-opt-card" style="justify-content:center;text-align:center" data-mcq-opt="${idx}">
              <div class="choice-title">${escapeHtml(opt)}</div>
            </button>`
            )
            .join("")}
        </div>
        <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 6: Guess by Image — Free Input
  if (fmt === "image_guess_input") {
    return `
      <div class="edu-card">
        <h2 class="task-question" style="margin-bottom:12px">${escapeHtml(card.prompt_title || "")}</h2>
        <div class="guess-art-box">
          <img class="guess-art-img" width="160" height="160" src="${cardIllustrationUrl(card.image_key)}" alt="" data-card-art="${card.image_key}" />
        </div>
        <form class="text-input-row" data-input-form>
          <input type="text" class="scrollify-input" data-guess-input placeholder="${escapeHtml((card.placeholder || "Введите ответ…").replace("...", "…"))}" autocomplete="off" autocapitalize="off" spellcheck="false" />
          <button type="submit" class="btn btn-primary btn-full">${t("btn_check")}</button>
        </form>
        <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 7: Sentence Builder
  if (fmt === "sentence_builder") {
    const allTokens = [...(card.correct_tokens || []), ...(card.distractor_tokens || [])]
      .map((tok, i) => ({ tok, i }))
      .sort((a, b) => a.tok.localeCompare(b.tok));
    const placeholderText = card.direction === "en_ru"
      ? "Tap words below to build the sentence"
      : "Нажимай на слова ниже, чтобы собрать фразу";
    return `
      <div class="edu-card">
        <h2 class="task-question">${escapeHtml(card.source_sentence)}</h2>
        <div class="sb-stage" data-sentence-drop>
          <span class="sb-placeholder">${placeholderText}</span>
        </div>
        <div class="sb-status-bar" data-sb-status></div>
        <div class="word-bank" data-word-bank>
          ${allTokens
            .map((item) => `<button type="button" class="word-token" data-bank-idx="${item.i}" data-tok="${escapeHtml(item.tok)}">${escapeHtml(item.tok)}</button>`)
            .join("")}
        </div>
        <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
        <button type="button" class="btn-tactile-check" data-check-sentence disabled>${t("btn_check")}</button>
        ${buildActionIconsHtml(card)}
      </div>
    `;
  }

  // Format 8: Standard Quiz (including Duolingo icon-only Listening tasks!)
  const isListeningQuiz = card.skill === "listening" && Boolean(card.tts_text);
  return `
    <div class="edu-card${card.card_role === "final_check" ? " edu-card--final" : ""}${isListeningQuiz ? " edu-card--listening" : ""}">
      <h2 class="task-question">${escapeHtml(card.question)}</h2>
      ${
        isListeningQuiz
          ? `
        <div class="duo-listen-row">
          <button type="button" class="duo-listen-btn is-normal" data-feed-tts aria-label="${isRu ? "Послушать" : "Listen"}">
            ${phIcon("speakerHigh")}
          </button>
          <button type="button" class="duo-listen-btn is-slow" data-feed-tts-slow aria-label="${isRu ? "Послушать медленно" : "Listen slowly"}">
            ${phIcon("turtle")}
          </button>
        </div>`
          : card.subtext
            ? `<div style="font-size:14px;color:var(--text-secondary);margin-bottom:14px">${escapeHtml(card.subtext)}</div>`
            : ""
      }
      <div class="option-stack" style="margin-bottom:4px">
        ${(card.options || [])
          .map(
            (opt, idx) => `
          <button type="button" class="choice-card sc-opt-card" data-mcq-opt="${idx}">
            <span class="sc-opt-key">${idx + 1}</span>
            <span class="choice-title">${escapeHtml(opt)}</span>
          </button>`
          )
          .join("")}
      </div>
      <div class="sc-scaffold-host" data-scaffold-host aria-live="polite"></div>
      ${buildActionIconsHtml(card)}
    </div>
  `;
}

function wireCardInteractions(slide, card, { t, targetLang, state, onCompleted, onNext, onOpenPaywall, onLimitsUpdated }) {
  let hintsUsed = 0;
  let attempts = 0;
  let wrongAttempts = 0;
  let solved = false;
  const isRuUi = state.bootstrap.user.ui_language === "ru";
  const scaffoldHost = slide.querySelector("[data-scaffold-host]");

  slide.querySelectorAll("[data-card-art]").forEach((img) => {
    attachSafeImgFallback(img, "topic", img.dataset.cardArt);
  });
  slide.querySelectorAll("[data-safe-mascot]").forEach((img) => {
    attachSafeImgFallback(img, "mascot");
  });

  // 1a. Inline 3D audio + floating ZERO-SHIFT tap-to-peek bubble (like Duolingo!)
  const peekBtn = slide.querySelector("[data-peek-word]");
  const peekPop = slide.querySelector("[data-peek-pop]");
  slide.querySelector("[data-word-audio]")?.addEventListener("click", (e) => {
    e.stopPropagation();
    playTapPop();
    speakText(card.tts_text || card.target_text, targetLang, e.currentTarget);
  });
  peekBtn?.addEventListener("click", (e) => {
    e.stopPropagation();
    haptic("light");
    playTapPop();
    if (card.tts_text || card.target_text) {
      speakText(card.tts_text || card.target_text, targetLang, null);
    }
    if (!peekPop) return;
    const wasHidden = peekPop.classList.contains("hidden");
    if (wasHidden) {
      hintsUsed = Math.min(3, hintsUsed + 1);
      const ex = card.example_target || "";
      const tr = card.translation || "";
      peekPop.innerHTML = ex
        ? `<div class="sc-peek-line"><strong>${escapeHtml(tr)}</strong></div><div class="sc-peek-ex">${escapeHtml(ex)}</div>`
        : `<div class="sc-peek-line"><strong>${escapeHtml(tr)}</strong></div>`;
      peekPop.classList.remove("hidden");
    } else {
      peekPop.classList.add("hidden");
    }
  });
  // Dismiss floating word-peek popover cleanly when tapping elsewhere on the slide!
  slide.addEventListener("click", (e) => {
    if (peekPop && !peekPop.classList.contains("hidden") && !e.target.closest("[data-peek-word], [data-peek-pop]")) {
      peekPop.classList.add("hidden");
    }
  });

  // 1b. Interactive Grammar Pattern Sandbox chips (no static tables!)
  const sbItems = card.sandbox_items || [];
  const sbEn = slide.querySelector("[data-sb-en]");
  const sbRu = slide.querySelector("[data-sb-ru]");
  const sbAudio = slide.querySelector("[data-sb-audio]");
  slide.querySelectorAll("[data-sb-chip]").forEach((chip) => {
    chip.addEventListener("click", () => {
      haptic("selection");
      const idx = Number(chip.dataset.sbChip);
      const item = sbItems[idx];
      if (!item) return;
      slide.querySelectorAll("[data-sb-chip]").forEach((c) => c.classList.toggle("is-active", c === chip));
      chip.classList.add("is-explored");
      if (sbEn) sbEn.textContent = item.example_en;
      if (sbRu) sbRu.textContent = item.example_ru;
      if (sbAudio) sbAudio.dataset.sbAudio = item.tts_text || item.example_en;
      if (state.bootstrap.user.tts_enabled !== false) {
        speakText(item.tts_text || item.example_en, targetLang, null);
      }
      const studyBtn = slide.querySelector("[data-study-done]");
      if (studyBtn && studyBtn.disabled) {
        studyBtn.disabled = false;
        studyBtn.textContent = isRuUi ? "ДАЛЕЕ" : "CONTINUE";
      }
    });
  });
  sbAudio?.addEventListener("click", () => {
    haptic("light");
    speakText(sbAudio.dataset.sbAudio, targetLang, sbAudio);
  });

  // 1b-2. Duolingo icon-only Listening buttons inside Feed listening quizzes
  slide.querySelector("[data-feed-tts]")?.addEventListener("click", (e) => {
    e.stopPropagation();
    haptic("light");
    speakText(card.tts_text, targetLang, e.currentTarget, { rate: 1.0 });
  });
  slide.querySelector("[data-feed-tts-slow]")?.addEventListener("click", (e) => {
    e.stopPropagation();
    haptic("light");
    speakText(card.tts_text, targetLang, e.currentTarget, { rate: 0.68 });
  });

  // 1c. Legacy fallback reveal tap
  slide.querySelector("[data-reveal-wrap]")?.addEventListener("click", (e) => {
    haptic("light");
    e.currentTarget.classList.toggle("is-revealed");
    onCompleted?.();
    api.acknowledgeStudy(card.id).catch(() => {});
  });

  // 1d. Grammar sandbox acknowledge button
  slide.querySelector("[data-study-done]")?.addEventListener("click", async () => {
    haptic("success");
    onCompleted?.();
    await api.acknowledgeStudy(card.id).catch(() => {});
    onNext();
  });

  // 2. Audio button
  slide.querySelector("[data-act-audio]")?.addEventListener("click", (e) => {
    speakText(card.tts_text, targetLang, e.currentTarget);
  });

  // 3. 3-Stage Progressive Hint button
  const hintBtn = slide.querySelector("[data-act-hint]");
  const hintDrawer = slide.querySelector("[data-hint-drawer]");
  const hintLabel = slide.querySelector("[data-hint-label]");
  const hintBody = slide.querySelector("[data-hint-body]");
  hintBtn?.addEventListener("click", async () => {
    if (hintsUsed >= 3) {
      hintDrawer?.classList.toggle("hidden");
      return;
    }
    hintsUsed += 1;
    haptic("light");
    hintBtn.classList.add("is-active");
    hintBtn.querySelectorAll(".hint-dot").forEach((d) => {
      if (Number(d.dataset.dot) <= hintsUsed) d.classList.add("is-lit");
    });

    try {
      const res = await api.requestHint(card.id, hintsUsed);
      hintLabel.textContent = t(`hint_stage_${res.stage}`);
      hintBody.textContent = res.text;
      hintDrawer.classList.remove("hidden");
    } catch {
      const localHints = card.hints || [];
      hintLabel.textContent = t(`hint_stage_${hintsUsed}`);
      hintBody.textContent = localHints[hintsUsed - 1] || localHints[localHints.length - 1] || "";
      hintDrawer.classList.remove("hidden");
    }
  });

  // 4. Save / Unsave button
  const saveBtn = slide.querySelector("[data-act-save]");
  saveBtn?.addEventListener("click", async () => {
    haptic("light");
    try {
      const res = await api.toggleSave(card.id);
      if (res.limits) onLimitsUpdated?.(res.limits);
      if (res.limit_reached) {
        showLimitModal({
          title: t("limit_saves_title"),
          desc: t("limit_saves_desc"),
          t,
          onOpenPaywall,
        });
        return;
      }
      card.is_saved = res.saved;
      saveBtn.classList.toggle("is-active", res.saved);
      saveBtn.innerHTML = res.saved ? CARD_ACTION_ICONS.saveFilled : CARD_ACTION_ICONS.save;
      if (res.new_achievements?.length) {
        res.new_achievements.forEach((a) =>
          showToast({
            title: `${t("ach_unlocked")} ${state.bootstrap.user.ui_language === "ru" ? a.title_ru : a.title_en}`,
            subtitle: state.bootstrap.user.ui_language === "ru" ? a.description_ru : a.description_en,
            icon: a.image,
          })
        );
      }
    } catch (err) {
      showToast({ title: "Error", subtitle: err.message });
    }
  });

  function renderScaffoldUI(res) {
    if (!scaffoldHost) return;
    document.getElementById("swipe-cue")?.remove();
    if (res.scaffold_stage === 1) {
      scaffoldHost.innerHTML = `
        <div class="sc-alert is-nudge" role="status">
          <div class="sc-alert-head">
            <span class="sc-alert-badge">${isRuUi ? "Намёк · 1/3" : "Nudge · 1/3"}</span>
            ${
              card.tts_text || card.target_text
                ? `<button type="button" class="sc-alert-audio" data-sc-tts="${escapeHtml(card.tts_text || card.target_text)}" aria-label="${isRuUi ? "Послушать" : "Listen"}">${phIcon("speakerHigh")}</button>`
                : ""
            }
          </div>
          <div class="sc-alert-body">${escapeHtml(res.nudge || "")}</div>
        </div>
      `;
    } else if (res.scaffold_stage === 2) {
      const extraBits = [res.first_token_hint ? `${isRuUi ? "Первое слово" : "First word"}: «${res.first_token_hint}»` : "", res.letter_hint ? `${isRuUi ? "Начало слова" : "Starts with"}: ${res.letter_hint}` : ""]
        .filter(Boolean)
        .join(" · ");
      const isChoiceFmt = card.format !== "image_guess_input" && card.format !== "sentence_builder";
      const s2Badge = isChoiceFmt
        ? isRuUi
          ? "Подсказка 50/50 · 2/3"
          : "50/50 Hint · 2/3"
        : isRuUi
          ? "Подсказка · 2/3"
          : "Hint · 2/3";
      scaffoldHost.innerHTML = `
        <div class="sc-alert is-hint" role="status">
          <div class="sc-alert-head">
            <span class="sc-alert-badge">${s2Badge}</span>
            ${
              card.tts_text || card.target_text
                ? `<button type="button" class="sc-alert-audio" data-sc-tts="${escapeHtml(card.tts_text || card.target_text)}" aria-label="${isRuUi ? "Послушать" : "Listen"}">${phIcon("speakerHigh")}</button>`
                : ""
            }
          </div>
          <div class="sc-alert-body">${escapeHtml(res.clue || "")}${extraBits ? `<div class="sc-alert-sub">${escapeHtml(extraBits)}</div>` : ""}</div>
        </div>
      `;
    } else if (res.scaffold_stage === 3 && res.interactive_breakdown) {
      const bd = res.interactive_breakdown;
      scaffoldHost.innerHTML = `
        <div class="sc-breakdown-card" role="status">
          <div class="sc-alert-head">
            <span class="sc-alert-badge is-breakdown">${isRuUi ? "Интерактивный разбор · 3/3" : "Interactive Review · 3/3"}</span>
          </div>
          <p class="sc-bd-tip">${escapeHtml(bd.tip || "")}</p>
          <button type="button" class="sc-bd-pair-btn" data-bd-lock>
            <span class="sc-bd-left">${escapeHtml(bd.left || card.target_text || "")}</span>
            <span class="sc-bd-arrow">${phIcon("arrowRight")}</span>
            <span class="sc-bd-right">${escapeHtml(bd.right || res.correct_display || "")}</span>
          </button>
          ${bd.example_en ? `<div class="sc-bd-example hidden" data-bd-example><div class="sc-bd-ex-en">${escapeHtml(bd.example_en)}</div>${bd.example_ru ? `<div class="sc-bd-ex-ru">${escapeHtml(bd.example_ru)}</div>` : ""}</div>` : ""}
          <button type="button" class="btn btn-primary btn-full hidden" style="margin-top:10px;min-height:46px" data-bd-next>
            ${isRuUi ? "Запомнил, дальше" : "Got it, continue"}
          </button>
        </div>
      `;
      const lockBtn = scaffoldHost.querySelector("[data-bd-lock]");
      const exBox = scaffoldHost.querySelector("[data-bd-example]");
      const nextBtn = scaffoldHost.querySelector("[data-bd-next]");
      lockBtn?.addEventListener("click", () => {
        haptic("success");
        playAnswerSfx(true);
        lockBtn.classList.add("is-locked");
        exBox?.classList.remove("hidden");
        nextBtn?.classList.remove("hidden");
        if (bd.tts_text) speakText(bd.tts_text, targetLang, null);
        solved = true;
        onCompleted?.();
        api.acknowledgeStudy(card.id).catch(() => {});
      });
      nextBtn?.addEventListener("click", () => {
        haptic("light");
        onNext();
      });
    }

    scaffoldHost.querySelectorAll("[data-sc-tts]").forEach((b) => {
      b.addEventListener("click", () => speakText(b.dataset.scTts, targetLang, b));
    });
  }

  async function finalizeAnswer(payload, { deferVfx = false } = {}) {
    attempts += 1;
    const attemptNum = Math.min(3, wrongAttempts + 1);
    const res = await api.submitAnswer({
      material_id: card.id,
      hints_used: hintsUsed,
      first_try: attempts === 1,
      attempt_num: attemptNum,
      ...payload,
    });

    if (res.is_correct) {
      solved = true;
      onCompleted?.();
      if (scaffoldHost) scaffoldHost.innerHTML = "";
    } else {
      wrongAttempts += 1;
      playAnswerSfx(false);
      haptic("error");

      // Eliminate wrong option(s) smoothly without shaking any other buttons!
      if (res.eliminated_index !== undefined && res.eliminated_index !== null) {
        const el = slide.querySelector(`[data-mcq-opt="${res.eliminated_index}"]`);
        if (el) {
          el.classList.add("is-eliminated");
          el.disabled = true;
        }
      }
      // Keep true 50/50 (at least 2 choices active) so Stage 2 never spoils the answer into a single button!
      if (res.extra_eliminated_index !== undefined && res.extra_eliminated_index !== null) {
        const activeLeft = slide.querySelectorAll("[data-mcq-opt]:not([disabled])").length;
        if (activeLeft > 2) {
          const el2 = slide.querySelector(`[data-mcq-opt="${res.extra_eliminated_index}"]`);
          if (el2) {
            el2.classList.add("is-eliminated");
            el2.disabled = true;
          }
        }
      }

      if (res.retry_allowed) {
        renderScaffoldUI(res);
        return res;
      }

      // Stage 3 Interactive Breakdown (no full-screen text dump — learner interacts right on card!)
      if (res.interactive_breakdown) {
        slide.querySelectorAll("[data-mcq-opt]").forEach((b) => {
          b.disabled = true;
        });
        renderScaffoldUI(res);
        return res;
      }
    }

    if (res.reward?.oranges_balance !== undefined) {
      state.bootstrap.user.oranges_balance = res.reward.oranges_balance;
    }
    if (res.new_achievements?.length) {
      res.new_achievements.forEach((a) =>
        showToast({
          title: `${t("ach_unlocked")} ${isRuUi ? a.title_ru : a.title_en}`,
          subtitle: isRuUi ? a.description_ru : a.description_en,
          icon: a.image,
        })
      );
    }

    const fireVfx = () => {
      triggerAnswerVFX({
        isCorrect: res.is_correct,
        tier: res.celebration_tier,
        streak: res.current_streak,
        reward: res.reward,
        explanation: res.explanation_wrong,
        correctDisplay: res.correct_display,
        t,
        onContinue: () => {
          if (res.is_correct) onNext();
        },
      });
    };

    if (deferVfx) {
      return { ...res, _fireVfx: fireVfx };
    }
    fireVfx();
    return res;
  }

  // Fallback for speaker avatars
  slide.querySelectorAll("[data-safe-avatar]").forEach((el) => attachSafeImgFallback(el, "mascot"));

  // MCQ (word_intro 4-choice, standard_quiz, chat_dialogue, image_guess_mcq)
  slide.querySelectorAll("[data-mcq-opt]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (solved || btn.disabled) return;
      const idx = Number(btn.dataset.mcqOpt);
      const isChat = card.format === "chat_dialogue";
      const res = await finalizeAnswer({ selected_index: idx }, { deferVfx: isChat });
      const fireVfx = res._fireVfx;

      if (res.is_correct) {
        btn.classList.add("is-correct");
        slide.querySelectorAll("[data-mcq-opt]").forEach((other) => {
          other.disabled = true;
          if (other !== btn) other.classList.add("is-dimmed");
        });
      }
      if (!isChat || !res.is_correct) return;

      const avatarEl = slide.querySelector("[data-chat-avatar]");
      const statusEl = slide.querySelector("[data-chat-status]");
      const thread = slide.querySelector("[data-chat-thread]");

      const avatarSrc = `./assets/avatars/${card.speaker_avatar || "avatar_1"}.png`;

      // 1) User's chosen reply glides smoothly into the conversation thread
      if (thread) {
        const userRow = document.createElement("div");
        userRow.className = "chat-row chat-row--user is-entering";
        userRow.innerHTML = `
          <div class="chat-bubble chat-bubble--reply">
            <div class="chat-bubble-text">${escapeHtml(card.options[idx])}</div>
            <span class="chat-reply-check">${phIcon("checkBold")}</span>
          </div>`;
        thread.appendChild(userRow);
        thread.scrollTop = thread.scrollHeight;
      }

      const followup =
        card.followup_reply ||
        (card.reply_followup
          ? { text: card.reply_followup, translation: card.reply_followup_translation || "" }
          : null);
      if (!followup || !thread) {
        setTimeout(() => fireVfx?.(), 240);
        return;
      }

      // 2) Short animated typing indicator from partner
      setTimeout(() => {
        if (statusEl) {
          statusEl.textContent = isRuUi ? "печатает..." : "typing...";
          statusEl.classList.add("is-typing");
        }
        const typingRow = document.createElement("div");
        typingRow.className = "chat-row chat-row--incoming is-entering";
        typingRow.dataset.chatTyping = "1";
        typingRow.innerHTML = `
          <img src="${avatarSrc}" alt="" class="chat-mini-avatar" />
          <div class="chat-bubble chat-bubble--typing" aria-label="typing">
            <span></span><span></span><span></span>
          </div>`;
        thread.appendChild(typingRow);
        thread.scrollTop = thread.scrollHeight;

        // 3) Partner sends lively follow-up reply bubble -> then result panel glides up
        setTimeout(() => {
          typingRow.remove();
          if (statusEl) {
            statusEl.textContent = isRuUi ? "в сети" : "online";
            statusEl.classList.remove("is-typing");
          }
          avatarEl?.classList.add("is-happy");
          const replyRow = document.createElement("div");
          replyRow.className = "chat-row chat-row--incoming is-entering";
          replyRow.innerHTML = `
            <img src="${avatarSrc}" alt="" class="chat-mini-avatar" />
            <div class="chat-bubble chat-bubble--incoming chat-bubble--followup">
              <div class="chat-bubble-text">${escapeHtml(followup.text)}</div>
              ${followup.translation ? `<div class="chat-bubble-trans">${escapeHtml(followup.translation)}</div>` : ""}
            </div>`;
          thread.appendChild(replyRow);
          thread.scrollTop = thread.scrollHeight;

          setTimeout(() => fireVfx?.(), 300);
        }, 460);
      }, 180);
    });
  });

  // Free text input (image_guess_input)
  slide.querySelector("[data-input-form]")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (solved) return;
    const input = slide.querySelector("[data-guess-input]");
    const val = input?.value?.trim() || "";
    if (!val) return;
    await finalizeAnswer({ text_answer: val });
  });

  // Two Columns Matching
  let selLeft = null;
  let selRight = null;
  let matchedCount = 0;
  const totalPairs = (card.pairs || []).length;

  function checkMatch() {
    if (!selLeft || !selRight) return;
    const lIdx = selLeft.dataset.matchLeft;
    const rIdx = selRight.dataset.matchRight;
    if (lIdx === rIdx) {
      haptic("success");
      selLeft.classList.remove("is-selected");
      selRight.classList.remove("is-selected");
      selLeft.classList.add("is-matched");
      selRight.classList.add("is-matched");
      selLeft.disabled = true;
      selRight.disabled = true;
      matchedCount += 1;
      selLeft = null;
      selRight = null;
      if (matchedCount >= totalPairs && !solved) {
        const verifiedPairs = (card.pairs || []).map((p) => [p.left, p.right]);
        finalizeAnswer({ pairs_completed: true, matched_pairs: verifiedPairs });
      }
    } else {
      haptic("error");
      const a = selLeft;
      const b = selRight;
      a.classList.remove("is-selected");
      b.classList.remove("is-selected");
      a.classList.add("is-shake");
      b.classList.add("is-shake");
      selLeft = null;
      selRight = null;
      setTimeout(() => {
        a.classList.remove("is-shake");
        b.classList.remove("is-shake");
      }, 360);
    }
  }

  slide.querySelectorAll("[data-match-left]").forEach((btn) =>
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      haptic("selection");
      slide.querySelectorAll("[data-match-left]").forEach((b) => b.classList.remove("is-selected"));
      btn.classList.add("is-selected");
      selLeft = btn;
      checkMatch();
    })
  );
  slide.querySelectorAll("[data-match-right]").forEach((btn) =>
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      haptic("selection");
      slide.querySelectorAll("[data-match-right]").forEach((b) => b.classList.remove("is-selected"));
      btn.classList.add("is-selected");
      selRight = btn;
      checkMatch();
    })
  );

  // Sentence Builder — Tactile Duolingo Tiles + Smooth FLIP Motion (Bank <-> Interactive Sentence Stage)
  const dropzone = slide.querySelector("[data-sentence-drop]");
  const statusBar = slide.querySelector("[data-sb-status]");
  const checkSentBtn = slide.querySelector("[data-check-sentence]");
  const chosen = [];

  function animateFlip(fromRect, targetEl) {
    if (!fromRect || !targetEl || document.documentElement.classList.contains("reduced-motion")) return;
    const toRect = targetEl.getBoundingClientRect();
    const dx = fromRect.left - toRect.left;
    const dy = fromRect.top - toRect.top;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
    targetEl.style.transition = "none";
    targetEl.style.transform = `translate3d(${dx}px, ${dy}px, 0) scale(0.95)`;
    targetEl.style.zIndex = "20";
    void targetEl.offsetWidth;
    targetEl.style.transition = "transform 280ms cubic-bezier(0.22, 1, 0.36, 1)";
    targetEl.style.transform = "translate3d(0, 0, 0) scale(1)";
    setTimeout(() => {
      targetEl.style.transition = "";
      targetEl.style.transform = "";
      targetEl.style.zIndex = "";
    }, 300);
  }

  function resetSentenceFeedback() {
    dropzone?.classList.remove("is-correct", "is-wrong");
    checkSentBtn?.classList.remove("is-correct-btn", "is-wrong-btn");
    if (statusBar) {
      statusBar.className = "sb-status-bar";
      statusBar.textContent = "";
    }
  }

  function syncSentenceUI(flipMeta = null) {
    if (!dropzone) return;
    resetSentenceFeedback();
    dropzone.classList.toggle("has-tokens", chosen.length > 0);
    // Preserve placeholder span while rebuilding placed chips
    const placeholder = dropzone.querySelector(".sb-placeholder");
    dropzone.innerHTML = "";
    if (placeholder) dropzone.appendChild(placeholder);

    chosen.forEach((entry, pos) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "word-token is-placed";
      chip.textContent = entry.tok;
      chip.addEventListener("click", () => {
        if (solved) return;
        haptic("light");
        const fromRect = chip.getBoundingClientRect();
        chosen.splice(pos, 1);
        entry.bankBtn.classList.remove("is-used");
        syncSentenceUI();
        animateFlip(fromRect, entry.bankBtn);
      });
      dropzone.appendChild(chip);
      if (flipMeta && flipMeta.addedIdx === pos) {
        animateFlip(flipMeta.fromRect, chip);
      }
    });
    if (checkSentBtn) checkSentBtn.disabled = chosen.length === 0;
  }

  slide.querySelectorAll("[data-bank-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (solved || btn.classList.contains("is-used")) return;
      haptic("selection");
      const fromRect = btn.getBoundingClientRect();
      btn.classList.add("is-used");
      const addedIdx = chosen.length;
      chosen.push({ tok: btn.dataset.tok, bankBtn: btn });
      syncSentenceUI({ addedIdx, fromRect });
    });
  });

  checkSentBtn?.addEventListener("click", async () => {
    if (solved || !chosen.length) return;
    const res = await finalizeAnswer({ tokens_answer: chosen.map((c) => c.tok) });
    if (res.is_correct) {
      dropzone?.classList.add("is-correct");
      checkSentBtn.classList.add("is-correct-btn");
      if (statusBar) {
        statusBar.className = "sb-status-bar is-visible is-ok";
        statusBar.innerHTML = `${phIcon("checkBold")} <span>${escapeHtml(t("correct_title"))}</span>`;
      }
    } else {
      dropzone?.classList.add("is-wrong");
      checkSentBtn.classList.add("is-wrong-btn");
      if (statusBar) {
        statusBar.className = "sb-status-bar is-visible is-err";
        statusBar.innerHTML = `${phIcon("xBold")} <span>${escapeHtml(t("wrong_title"))}</span>`;
      }
    }
  });
}

export function showLimitModal({ title, desc, t, onOpenPaywall }) {
  const modal = document.getElementById("modal-root");
  if (!modal) return;
  modal.classList.remove("hidden");
  modal.innerHTML = `
    <div class="modal-sheet">
      <div class="modal-handle"></div>
      <div class="flow-mascot-box" style="margin:4px 0 12px">
        <img class="flow-mascot-img sad-mascot-img" style="width:118px;height:118px" src="./assets/mascot/capybara_sad_limit.png" alt="Capybara" data-safe-mascot />
      </div>
      <h2 class="flow-heading" style="font-size:21px;text-align:center">${escapeHtml(title)}</h2>
      <p class="flow-sub" style="text-align:center;margin-bottom:18px">${escapeHtml(desc)}</p>
      <div style="display:flex;flex-direction:column;gap:10px">
        <button type="button" class="btn btn-primary btn-full" data-go-prem>${t("btn_open_premium")}</button>
        <button type="button" class="btn btn-secondary btn-full" data-close-modal>${t("btn_close")}</button>
      </div>
    </div>
  `;
  modal.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
  const close = () => {
    modal.classList.add("hidden");
    modal.innerHTML = "";
  };
  modal.addEventListener("click", (e) => {
    if (e.target === modal) close();
  });
  modal.querySelector("[data-close-modal]")?.addEventListener("click", close);
  modal.querySelector("[data-go-prem]")?.addEventListener("click", () => {
    close();
    onOpenPaywall?.();
  });
}

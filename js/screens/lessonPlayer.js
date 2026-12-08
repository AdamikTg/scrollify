import { api, haptic } from "../api.js?v=1796738671";
import { playAnswerSfx, playTapPop, speakText } from "../audio.js?v=1796738671";
import { attachSafeImgFallback, phIcon } from "../icons.js?v=1796738671";
import { escapeHtml } from "../vfx.js?v=1796738671";

/**
 * Scrollify 7-Stage Interactive Lesson & Placement Player (Duolingo-inspired):
 *   Stage 1: Vocabulary Introduction (vocab_intro)
 *   Stage 2: Grammar Rule Explanation (grammar_intro)
 *   Stage 3: Real-Life Context & Dialogue Demonstration (context_demo)
 *   Stage 4: Primary Practice (2x2 image_choice, image_word, translate, match_pairs)
 *   Stage 5: Practical Application (Capybara speech bubble + tappable word hints,
 *            non-shifting notebook-line sentence_builder, self-typed type_word,
 *            fill_blank, listening_choice, chat_dialogue, error_correction)
 *   Stage 6: Knowledge Checkpoint (zero pre-hints, >=70% pass required)
 *   Stage 7: Results & Next Lesson Unlock
 *
 * Enforces strict forward no-skip (server + client) while preserving free backward
 * navigation to review earlier explanations & words!
 */

function highlightSubstring(text, needle) {
  const safeText = escapeHtml(text || "");
  if (!needle) return safeText;
  const safeNeedle = escapeHtml(needle);
  const idx = safeText.toLowerCase().indexOf(safeNeedle.toLowerCase());
  if (idx === -1) return safeText;
  return (
    safeText.slice(0, idx) +
    `<mark class="lp-mark">${safeText.slice(idx, idx + safeNeedle.length)}</mark>` +
    safeText.slice(idx + safeNeedle.length)
  );
}

function buildDottedSpeechTokens(sentence, wordHints) {
  if (!wordHints || !Object.keys(wordHints).length) {
    return escapeHtml(sentence || "");
  }
  const raw = String(sentence || "");
  const fullClean = raw.trim().replace(/^[.,!?;:«»"']+|[.,!?;:«»"']+$/g, "").toLowerCase();
  if (fullClean && wordHints[fullClean]) {
    return `<button type="button" class="duo-dotted-word" data-word-hint="${escapeHtml(wordHints[fullClean])}" data-word-raw="${escapeHtml(fullClean)}">${escapeHtml(raw)}</button>`;
  }
  return raw
    .split(/(\s+)/)
    .map((part) => {
      if (/^\s+$/.test(part)) return part;
      const clean = part.replace(/^[.,!?;:«»"']+|[.,!?;:«»"']+$/g, "").toLowerCase();
      const hint = wordHints[clean];
      if (!hint) return escapeHtml(part);
      return `<button type="button" class="duo-dotted-word" data-word-hint="${escapeHtml(hint)}" data-word-raw="${escapeHtml(clean)}">${escapeHtml(part)}</button>`;
    })
    .join("");
}

function stepBadgeInfo(step, lessonKind, isRu) {
  if (step.is_error_retry) return { text: isRu ? "РАБОТА НАД ОШИБКОЙ" : "MISTAKE FIX", cls: "is-adaptive" };
  if (step.is_hard) return { text: isRu ? "СЛОЖНОЕ ЗАДАНИЕ" : "HARD EXERCISE", cls: "is-hard" };
  if (step.is_adaptive_review) return { text: (step.adaptive_badge || (isRu ? "ПОВТОРЕНИЕ" : "SMART REVIEW")).toUpperCase(), cls: "is-adaptive" };
  if (lessonKind === "checkpoint" || step.stage === 6) return { text: isRu ? "ЭТАП 6 · ПРОВЕРКА ЗНАНИЙ" : "STAGE 6 · CHECKPOINT", cls: "is-checkpoint" };
  if (step.is_new_word) return { text: isRu ? "НОВОЕ СЛОВО" : "NEW WORD", cls: "is-new" };

  const map = {
    word_discover: isRu ? "НОВОЕ СЛОВО" : "NEW WORD",
    vocab_intro: isRu ? "НОВЫЕ СЛОВА" : "NEW WORDS",
    grammar_intro: isRu ? "ИНТЕРАКТИВНЫЙ ПАТТЕРН" : "INTERACTIVE PATTERN",
    context_demo: isRu ? "ЖИВОЙ ДИАЛОГ" : "LIVE DIALOGUE",
    image_choice: isRu ? "ВЫБЕРИ КАРТИНКУ" : "PICTURE CHOICE",
    image_word: isRu ? "СЛОВО ПО КАРТИНКЕ" : "PICTURE MATCH",
    translate_en_ru: isRu ? "ПЕРЕВОД" : "TRANSLATION",
    match_pairs: isRu ? "СОЕДИНИ ПАРЫ" : "MATCH PAIRS",
    multiple_choice: isRu ? "ВЫБОР ВАРИАНТА" : "MULTIPLE CHOICE",
    translate_ru_en: isRu ? "ПРИМЕНЕНИЕ" : "APPLICATION",
    sentence_builder: isRu ? "СОБЕРИ ПРЕДЛОЖЕНИЕ" : "BUILD SENTENCE",
    fill_blank: isRu ? "ЗАПОЛНИ ПРОПУСК" : "FILL BLANK",
    type_word: isRu ? "ВВЕДИ СЛОВО САМ" : "TYPE WORD",
    listening_choice: isRu ? "НА СЛУХ" : "LISTENING",
    chat_dialogue: isRu ? "ДИАЛОГ" : "DIALOGUE",
    error_correction: isRu ? "ИСПРАВЬ ОШИБКУ" : "FIX ERROR",
  };
  return { text: map[step.type] || (isRu ? "ПРАКТИКА" : "PRACTICE"), cls: "" };
}

export async function openLessonPlayer({
  container,
  state,
  topicId,
  lessonId,
  restart = false,
  onExit,
  onStartNextLesson,
}) {
  const isRu = state.bootstrap.user.ui_language === "ru";
  const targetLang = state.bootstrap.user.direction === "ru_en" ? "en" : "ru";

  container.classList.remove("hidden", "is-closing");
  container.innerHTML = `
    <div class="lesson-shell">
      <div class="lesson-loading">
        <img src="./assets/mascot/capybara_master.png" alt="Scrollify" class="lesson-loading-mascot" data-safe-mascot />
        <p>${isRu ? "Загружаем урок..." : "Loading lesson..."}</p>
      </div>
    </div>
  `;
  container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

  let session;
  try {
    session = await api.startLesson(topicId, lessonId, restart);
  } catch (err) {
    container.innerHTML = `
      <div class="lesson-shell">
        <div class="lesson-loading">
          <img src="./assets/mascot/capybara_sad_limit.png" alt="Scrollify" class="lesson-loading-mascot" data-safe-mascot />
          <h2 style="margin:8px 0 6px;font-size:19px;font-weight:600">${isRu ? "Урок пока закрыт" : "Lesson Locked"}</h2>
          <p style="color:var(--text-secondary);max-width:290px;text-align:center">${escapeHtml(err?.message || "")}</p>
          <button type="button" class="lp-3d-btn lp-3d-btn-primary" style="margin-top:16px;max-width:260px" data-lesson-close>
            ${isRu ? "Вернуться к маршруту" : "Back to Path"}
          </button>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    container.querySelector("[data-lesson-close]")?.addEventListener("click", () => closePlayer(false));
    return;
  }

  const steps = session.steps || [];
  let maxUnlockedIdx = Math.min(Math.max(0, Number(session.current_step_index || 0)), Math.max(0, steps.length - 1));
  let viewIdx = maxUnlockedIdx;
  let isSubmitting = false;
  let comboStreak = 0;
  let stepStartedAt = performance.now();
  let stepHintsUsed = 0;
  let stepWrongAttempts = 0;

  function closePlayer(refreshNeeded = true) {
    container.classList.add("is-closing");
    setTimeout(() => {
      container.classList.add("hidden");
      container.classList.remove("is-closing");
      container.innerHTML = "";
      onExit?.(refreshNeeded);
    }, 180);
  }

  async function finishLesson() {
    container.innerHTML = `
      <div class="lesson-shell">
        <div class="lesson-loading">
          <img src="./assets/mascot/capybara_celebrate.png" alt="Scrollify" class="lesson-loading-mascot" data-safe-mascot />
          <p>${isRu ? "Сохраняем твой прогресс..." : "Saving your progress..."}</p>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

    try {
      const res = await api.completeLesson(topicId, lessonId);
      renderResultsScreen(res);
    } catch (err) {
      container.innerHTML = `
        <div class="lesson-shell">
          <div class="lesson-loading">
            <p>${escapeHtml(err?.message || "Ошибка завершения урока")}</p>
            <button type="button" class="lp-3d-btn lp-3d-btn-primary" style="margin-top:14px;max-width:240px" data-lesson-close>
              ${isRu ? "К маршруту" : "Back to Path"}
            </button>
          </div>
        </div>
      `;
      container.querySelector("[data-lesson-close]")?.addEventListener("click", () => closePlayer(true));
    }
  }

  function renderResultsScreen(res) {
    const mascotImg =
      res.capybara_mood === "celebrate"
        ? "./assets/mascot/capybara_celebrate.png"
        : res.capybara_mood === "happy"
          ? "./assets/mascot/capybara_master.png"
          : "./assets/mascot/capybara_thinking.png";

    playAnswerSfx(Boolean(res.passed));
    haptic(res.passed ? "success" : "warning");

    const headline = res.passed
      ? res.topic_completed
        ? isRu
          ? "Тема полностью освоена!"
          : "Topic Completed!"
        : isRu
          ? "Урок успешно пройден!"
          : "Lesson Complete!"
      : isRu
        ? "Почти получилось — повторим ошибки"
        : "Almost there — let's review";

    const subline = res.passed
      ? isRu
        ? `Этап 7 · Тема «${res.topic_title}»`
        : `Stage 7 · «${res.topic_title}»`
      : isRu
        ? `Для сдачи проверки нужно от ${res.pass_threshold}% (сейчас ${res.accuracy_pct}%). Посмотри рекомендации ниже и сдай уверенно!`
        : `Pass threshold is ${res.pass_threshold}% (scored ${res.accuracy_pct}%). Review below and retry!`;

    const wordsHtml = (res.learned_words || []).length
      ? `
        <div class="lr-section">
          <div class="lr-section-title">${isRu ? "Изученные слова" : "Words Practiced"}</div>
          <div class="lr-chips">
            ${res.learned_words
              .map(
                (w) =>
                  `<span class="lr-word-chip"><strong>${escapeHtml(w.word)}</strong> — ${escapeHtml(w.translation)}</span>`
              )
              .join("")}
          </div>
        </div>`
      : "";

    const rulesHtml = (res.learned_rules || []).length
      ? `
        <div class="lr-section">
          <div class="lr-section-title">${isRu ? "Грамматика урока" : "Grammar Rules"}</div>
          <div class="lr-chips">
            ${res.learned_rules
              .map((r) => `<span class="lr-rule-chip">${phIcon("lightbulb")}<span>${escapeHtml(r.title)}</span></span>`)
              .join("")}
          </div>
        </div>`
      : "";

    const recHtml = (res.recommendations || []).length
      ? `
        <div class="lr-section">
          <div class="lr-section-title">${isRu ? "Рекомендации системы" : "Adaptive Notes"}</div>
          <div class="lr-recs">
            ${res.recommendations.map((rec) => `<div class="lr-rec-item">${escapeHtml(rec)}</div>`).join("")}
          </div>
        </div>`
      : "";

    const nextFocus = res.next_focus;

    container.innerHTML = `
      <div class="lesson-shell lr-shell">
        <div class="lr-scroll">
          <div class="lr-hero">
            <img src="${mascotImg}" alt="Capybara" class="lr-mascot" data-safe-mascot />
            <h1 class="lr-title">${headline}</h1>
            <p class="lr-sub">${escapeHtml(subline)}</p>
          </div>

          <div class="lr-metrics-grid">
            <div class="lr-metric is-good">
              <div class="lr-metric-val tabular">${res.correct_count}</div>
              <div class="lr-metric-lbl">${isRu ? "Верно" : "Correct"}</div>
            </div>
            <div class="lr-metric is-err">
              <div class="lr-metric-val tabular">${res.wrong_count}</div>
              <div class="lr-metric-lbl">${isRu ? "Ошибки" : "Mistakes"}</div>
            </div>
            <div class="lr-metric is-acc">
              <div class="lr-metric-val tabular">${res.accuracy_pct}%</div>
              <div class="lr-metric-lbl">${isRu ? "Точность" : "Accuracy"}</div>
            </div>
          </div>

          ${
            res.passed
              ? `
            <div class="lr-reward-bar">
              <div class="lr-reward-item">
                <img src="./assets/pet/items/orange_currency.png" alt="Oranges" class="lr-orange-ic" />
                <span class="tabular">+${res.oranges_awarded} ${isRu ? "апельсинов" : "oranges"}</span>
              </div>
              <div class="lr-reward-divider"></div>
              <div class="lr-reward-item tabular">
                ${phIcon("sparkle")}<span>+${res.xp_awarded} XP ${isRu ? "капибаре" : "pet XP"}</span>
              </div>
            </div>
          `
              : ""
          }

          <div class="lr-topic-progress">
            <div class="lr-tp-row">
              <span>${isRu ? "Прогресс темы" : "Topic Progress"}: <strong>${escapeHtml(res.topic_title)}</strong></span>
              <span class="tabular">${res.topic_progress_pct}%</span>
            </div>
            <div class="lr-tp-track"><div class="lr-tp-fill" style="width:${res.topic_progress_pct}%"></div></div>
          </div>

          ${wordsHtml}
          ${rulesHtml}
          ${recHtml}
        </div>

        <div class="lr-footer">
          ${
            !res.passed
              ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-lr-retry>
                   ${isRu ? "Пройти проверку ещё раз" : "Retry Checkpoint"}
                 </button>`
              : nextFocus
                ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-lr-next>
                     ${isRu ? `Далее: ${escapeHtml(nextFocus.lesson_title)}` : `Next: ${escapeHtml(nextFocus.lesson_title)}`}
                   </button>`
                : ""
          }
          <button type="button" class="lp-3d-btn lp-3d-btn-secondary" data-lr-done>
            ${isRu ? "К маршруту обучения" : "Back to Learning Path"}
          </button>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    container.querySelector("[data-lr-done]")?.addEventListener("click", () => {
      haptic("light");
      closePlayer(true);
    });
    container.querySelector("[data-lr-retry]")?.addEventListener("click", () => {
      haptic("medium");
      onStartNextLesson?.(topicId, lessonId, true);
    });
    container.querySelector("[data-lr-next]")?.addEventListener("click", () => {
      haptic("medium");
      if (nextFocus) {
        onStartNextLesson?.(nextFocus.topic_id, nextFocus.lesson_id, false);
      } else {
        closePlayer(true);
      }
    });
  }

  function openReferenceOverlay(customReview = null) {
    const refData = customReview || session.reference;
    if (!refData) return;
    const modal = container.querySelector("#lesson-ref-modal");
    if (!modal) return;
    stepHintsUsed += 1;

    const rulesHtml = (refData.rules || [])
      .map((r) => {
        const chips = r.interactive_chips || [];
        const cards = chips.length
          ? chips.map((ch) => ({
              left: ch.chip_label,
              right: ch.example_en || ch.meaning,
              sub: ch.example_ru || "",
              tts: ch.tts_text || ch.example_en || ch.chip_label,
            }))
          : (r.table || []).map((row) => ({
              left: row.left,
              right: row.right,
              sub: "",
              tts: row.left,
            }));
        return `
        <div class="gb-rule-card">
          <div class="gb-rule-title">${escapeHtml(r.title)}</div>
          <p class="gb-rule-sum">${escapeHtml(r.summary)}</p>
          <div class="gb-phrase-grid">
            ${cards
              .map(
                (c) => `
              <button type="button" class="gb-phrase-btn" data-ref-tts="${escapeHtml(c.tts)}" data-ref-card>
                <span class="gb-phrase-copy">
                  <span class="gb-phrase-en">${escapeHtml(c.left)}</span>
                  <span class="gb-phrase-ru">${escapeHtml(c.right)}${c.sub ? ` · ${escapeHtml(c.sub)}` : ""}</span>
                </span>
                <span class="gb-phrase-ic">${phIcon("speakerHigh")}</span>
              </button>`
              )
              .join("")}
          </div>
          ${r.contrast_tip ? `<div class="lt-tip-box" style="margin-top:8px"><div class="lt-tip-icon">${phIcon("lightbulb")}</div><div class="lt-tip-text">${escapeHtml(r.contrast_tip)}</div></div>` : ""}
        </div>`;
      })
      .join("");

    const wordsHtml = (refData.words || [])
      .map(
        (w) => `
        <div class="gb-word-row">
          <div>
            <div class="gb-w-en">${escapeHtml(w.word)} <span class="gb-w-ipa">${escapeHtml(w.ipa || "")}</span></div>
            <div class="gb-w-ru">${escapeHtml(w.translation)}</div>
            <div class="gb-w-ex">${escapeHtml(w.example)}</div>
          </div>
          <button type="button" class="lt-tts-btn is-sm" data-ref-tts="${escapeHtml(w.word)}">${phIcon("speakerHigh")}</button>
        </div>`
      )
      .join("");

    modal.innerHTML = `
      <div class="lp-sheet">
        <div class="lp-sheet-handle"></div>
        <div class="lp-sheet-head">
          <div style="flex:1">
            <h3 class="lp-sheet-title">${escapeHtml(session.topic.title)}</h3>
            <div class="lp-sheet-meta">${isRu ? "Конспект слов и правил" : "Lesson Notes"}</div>
          </div>
          <button type="button" class="lp-sheet-x" data-close-ref aria-label="Close">${phIcon("xBold")}</button>
        </div>
        ${rulesHtml}
        ${wordsHtml ? `<div class="gb-section-lbl" style="margin-top:12px">${isRu ? "Слова темы" : "Words"}</div><div class="gb-words-list">${wordsHtml}</div>` : ""}
      </div>
    `;
    modal.classList.remove("hidden");
    modal.querySelector("[data-close-ref]")?.addEventListener("click", () => modal.classList.add("hidden"));
    modal.onclick = (e) => {
      if (e.target === modal) modal.classList.add("hidden");
    };
    modal.querySelectorAll("[data-ref-tts]").forEach((b) => {
      b.addEventListener("click", () => {
        if (b.hasAttribute("data-ref-card")) {
          const parent = b.closest(".gb-phrase-grid");
          parent?.querySelectorAll("[data-ref-card]").forEach((c) => c.classList.toggle("is-active", c === b));
          haptic("selection");
        }
        if (state.bootstrap.user.tts_enabled !== false) speakText(b.dataset.refTts, targetLang, b);
      });
    });
  }

  function showFeedbackDrawer({ isCorrect, expected, explanation, reviewMaterial, interactiveBreakdown, onContinue }) {
    const host = container.querySelector("#lesson-feedback-host");
    if (!host) {
      onContinue();
      return;
    }
    playAnswerSfx(Boolean(isCorrect));
    haptic(isCorrect ? "success" : "error");

    // Stage 3 Interactive Breakdown (NOT a static text wall — learner taps the glowing pair to lock it in!)
    if (!isCorrect && interactiveBreakdown) {
      const bd = interactiveBreakdown;
      host.innerHTML = `
        <div class="lf-drawer is-wrong">
          <div class="lf-head">
            <span class="lf-status-icon">${phIcon("lightbulb")}</span>
            <div style="flex:1;min-width:0">
              <div class="lf-title">${isRu ? "Интерактивный разбор · 3/3" : "Interactive Review · 3/3"}</div>
              <div class="lf-expected">${escapeHtml(bd.tip || "")}</div>
            </div>
          </div>

          <button type="button" class="sc-bd-pair-btn" data-lf-bd-lock>
            <span class="sc-bd-left">${escapeHtml(bd.left || "")}</span>
            <span class="sc-bd-arrow">${phIcon("arrowRight")}</span>
            <span class="sc-bd-right">${escapeHtml(bd.right || expected || "")}</span>
          </button>

          ${
            bd.example_en
              ? `<div class="sc-bd-example hidden" data-lf-bd-ex>
                   <div class="sc-bd-ex-en">${escapeHtml(bd.example_en)}</div>
                   ${bd.example_ru ? `<div class="sc-bd-ex-ru">${escapeHtml(bd.example_ru)}</div>` : ""}
                 </div>`
              : ""
          }

          <div class="lf-actions" style="margin-top:12px">
            <button type="button" class="lp-3d-btn lp-3d-btn-danger" data-lf-continue disabled>
              ${isRu ? "СНАЧАЛА НАЖМИ НА СВЯЗКУ ВЫШЕ" : "TAP THE PAIR ABOVE FIRST"}
            </button>
          </div>
        </div>
      `;
      const lockBtn = host.querySelector("[data-lf-bd-lock]");
      const exEl = host.querySelector("[data-lf-bd-ex]");
      const contBtn = host.querySelector("[data-lf-continue]");
      lockBtn?.addEventListener("click", () => {
        haptic("success");
        playAnswerSfx(true);
        lockBtn.classList.add("is-locked");
        exEl?.classList.remove("hidden");
        if (bd.tts_text && state.bootstrap.user.tts_enabled !== false) {
          speakText(bd.tts_text, targetLang, null);
        }
        if (contBtn) {
          contBtn.disabled = false;
          contBtn.classList.remove("lp-3d-btn-danger");
          contBtn.classList.add("lp-3d-btn-primary");
          contBtn.textContent = isRu ? "ЗАПОМНИЛ, ДАЛЕЕ" : "GOT IT, CONTINUE";
        }
      });
      contBtn?.addEventListener("click", () => {
        if (contBtn.disabled) return;
        haptic("light");
        onContinue();
      });
      return;
    }

    const hasReview =
      reviewMaterial && ((reviewMaterial.words && reviewMaterial.words.length) || (reviewMaterial.rules && reviewMaterial.rules.length));

    host.innerHTML = `
      <div class="lf-drawer ${isCorrect ? "is-correct" : "is-wrong"}">
        <div class="lf-head">
          <span class="lf-status-icon">${phIcon(isCorrect ? "checkBold" : "xBold")}</span>
          <div style="flex:1;min-width:0">
            <div class="lf-title">
              ${
                isCorrect
                  ? isRu
                    ? "Верно!"
                    : "Correct!"
                  : isRu
                    ? "Обрати внимание на ошибку"
                    : "Not quite right"
              }
            </div>
            ${
              !isCorrect && expected
                ? `<div class="lf-expected">${isRu ? "Правильный ответ" : "Correct answer"}: <strong>${escapeHtml(expected)}</strong></div>`
                : ""
            }
          </div>
        </div>
        ${explanation ? `<p class="lf-explanation">${escapeHtml(explanation)}</p>` : ""}
        <div class="lf-actions">
          ${
            hasReview
              ? `<button type="button" class="lp-3d-btn lp-3d-btn-explain" data-lf-explain>
                   ${isRu ? "ОБЪЯСНЕНИЕ ПРАВИЛА" : "EXPLAIN RULE"}
                 </button>`
              : ""
          }
          <button type="button" class="lp-3d-btn ${isCorrect ? "lp-3d-btn-success" : "lp-3d-btn-danger"}" data-lf-continue>
            ${isRu ? "ДАЛЕЕ" : "CONTINUE"}
          </button>
        </div>
      </div>
    `;
    host.querySelector("[data-lf-explain]")?.addEventListener("click", () => {
      haptic("light");
      openReferenceOverlay(reviewMaterial);
    });
    host.querySelector("[data-lf-continue]")?.addEventListener("click", () => {
      haptic("light");
      onContinue();
    });
  }

  function renderLessonScaffold(res, step) {
    const host = container.querySelector("#lesson-scaffold-host");
    if (!host) return;
    const tts = step.tts_text || step.target_word || "";
    if (res.scaffold_stage === 1) {
      host.innerHTML = `
        <div class="sc-alert is-nudge" role="status">
          <div class="sc-alert-head">
            <span class="sc-alert-badge">${isRu ? "Намёк · 1/3" : "Nudge · 1/3"}</span>
            ${tts ? `<button type="button" class="sc-alert-audio" data-sc-tts="${escapeHtml(tts)}" aria-label="${isRu ? "Послушать" : "Listen"}">${phIcon("speakerHigh")}</button>` : ""}
          </div>
          <div class="sc-alert-body">${escapeHtml(res.nudge || "")}</div>
        </div>
      `;
    } else if (res.scaffold_stage === 2) {
      const extraBits = [
        res.first_token_hint ? `${isRu ? "Первое слово" : "First word"}: «${res.first_token_hint}»` : "",
        res.letter_hint ? `${isRu ? "Начало слова" : "Starts with"}: ${res.letter_hint}` : "",
      ]
        .filter(Boolean)
        .join(" · ");
      const isChoiceStep = step.type !== "type_word" && step.type !== "sentence_builder";
      const badgeLabel = isChoiceStep
        ? isRu
          ? "Подсказка 50/50 · 2/3"
          : "50/50 Hint · 2/3"
        : isRu
          ? "Подсказка · 2/3"
          : "Hint · 2/3";
      host.innerHTML = `
        <div class="sc-alert is-hint" role="status">
          <div class="sc-alert-head">
            <span class="sc-alert-badge">${badgeLabel}</span>
            ${tts ? `<button type="button" class="sc-alert-audio" data-sc-tts="${escapeHtml(tts)}" aria-label="${isRu ? "Послушать" : "Listen"}">${phIcon("speakerHigh")}</button>` : ""}
          </div>
          <div class="sc-alert-body">${escapeHtml(res.clue || "")}${extraBits ? `<div class="sc-alert-sub">${escapeHtml(extraBits)}</div>` : ""}</div>
        </div>
      `;
    }
    host.querySelectorAll("[data-sc-tts]").forEach((b) => {
      b.addEventListener("click", () => {
        if (state.bootstrap.user.tts_enabled !== false) speakText(b.dataset.scTts, step.tts_lang || targetLang, b);
      });
    });
  }

  async function submitAndAdvance(answer, { skipFeedback = false } = {}) {
    if (isSubmitting) return;
    isSubmitting = true;
    const step = steps[viewIdx];
    const elapsedMs = Math.round(Math.max(100, performance.now() - stepStartedAt));
    const attemptNum = Math.min(3, stepWrongAttempts + 1);
    try {
      const res = await api.submitLessonStep(topicId, lessonId, viewIdx, answer, stepHintsUsed, elapsedMs, attemptNum);

      // Progressive Stage 1 (Nudge) & Stage 2 (50/50 Hint): stay on step & let learner retry!
      if (res.retry_allowed) {
        stepWrongAttempts += 1;
        isSubmitting = false;
        playAnswerSfx(false);
        haptic("error");

        // Dim eliminated option(s) smoothly without shifting layout!
        // Keep true 50/50 (at least 2 active options) so Stage 2 never spoils the answer to 1 button!
        const dimByVal = (val) => {
          if (!val) return;
          container.querySelectorAll("[data-opt-val]").forEach((btn) => {
            if (btn.dataset.optVal === val) {
              btn.classList.remove("is-selected");
              btn.classList.add("is-eliminated");
              btn.disabled = true;
            }
          });
        };
        dimByVal(res.eliminated_option);
        if (res.extra_eliminated_option && container.querySelectorAll("[data-opt-val]:not([disabled])").length > 2) {
          dimByVal(res.extra_eliminated_option);
        }

        renderLessonScaffold(res, step);
        const checkBtn = container.querySelector("#lesson-check-btn");
        if (checkBtn) {
          checkBtn.disabled = step.type !== "type_word" && step.type !== "sentence_builder";
        }
        return;
      }

      if (res.appended_step) {
        steps.push(res.appended_step);
      }
      if (!res.is_teach) {
        comboStreak = res.is_correct ? comboStreak + 1 : 0;
      }

      const proceed = () => {
        maxUnlockedIdx = Math.max(maxUnlockedIdx, res.next_step_index);
        viewIdx = maxUnlockedIdx;
        isSubmitting = false;
        if (res.is_last_step || maxUnlockedIdx >= steps.length) {
          finishLesson();
        } else {
          renderStep();
        }
      };

      if (skipFeedback || res.is_teach) {
        proceed();
      } else {
        showFeedbackDrawer({
          isCorrect: res.is_correct,
          expected: res.expected,
          explanation: res.explanation,
          reviewMaterial: res.review_material,
          interactiveBreakdown: res.interactive_breakdown,
          onContinue: proceed,
        });
      }
    } catch (err) {
      isSubmitting = false;
      const errEl = container.querySelector("#lesson-inline-error");
      if (errEl) {
        errEl.textContent = err?.message || (isRu ? "Ошибка сети, попробуй ещё раз" : "Network error, try again");
        errEl.classList.remove("hidden");
      }
    }
  }

  function renderStep() {
    const step = steps[viewIdx];
    if (!step) {
      finishLesson();
      return;
    }

    stepStartedAt = performance.now();
    stepHintsUsed = 0;
    stepWrongAttempts = 0;

    const isReviewingPast = viewIdx < maxUnlockedIdx;
    const pct = Math.round((maxUnlockedIdx / Math.max(1, steps.length)) * 100);
    const badge = stepBadgeInfo(step, session.lesson.kind, isRu);
    const isGoldenBar = comboStreak >= 3;
    const peekWords = step.peek_words || [];

    let bodyHtml = "";
    let footerHtml = "";

    // =========================================================================
    // STAGE 1: GRADUAL INTERACTIVE NEW WORD (1 Word + Audio + 4 Choice Buttons!)
    // =========================================================================
    if (step.type === "word_discover") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt || (isRu ? "Новое слово — выбери значение" : "New word — pick its meaning"))}</h2>
          <div class="sc-discover-card">
            ${step.image ? `<img src="${escapeHtml(step.image)}" alt="" width="76" height="76" class="sc-discover-img" />` : ""}
            <div class="sc-discover-main">
              <div class="duo-word-audio-row" style="margin-bottom:4px">
                <button type="button" class="duo-audio-sq" data-tts-text="${escapeHtml(step.tts_text || step.target_word)}" aria-label="${isRu ? "Послушать слово" : "Listen"}">
                  ${phIcon("speakerHigh")}
                </button>
                <div>
                  <span class="duo-target-word">${buildDottedSpeechTokens(step.target_word, step.word_hints)}</span>
                  ${step.ipa ? `<div class="lt-word-ipa">${escapeHtml(step.ipa)}</div>` : ""}
                </div>
                <div class="duo-hint-popover hidden" id="word-hint-pop"></div>
              </div>
              <div class="sc-discover-tap-cue">${isRu ? "Нажми на слово или динамик, чтобы услышать произношение и подсмотреть значение" : "Tap the word or speaker for pronunciation & meaning"}</div>
            </div>
          </div>

          <div class="le-options-list" role="group" aria-label="${isRu ? "Варианты перевода" : "Options"}">
            ${(step.options || [])
              .map(
                (opt, i) => `
              <button type="button" class="le-option-btn" data-opt-val="${escapeHtml(opt)}">
                <span class="le-opt-idx">${i + 1}</span>
                <span class="le-opt-text">${escapeHtml(opt)}</span>
              </button>
            `
              )
              .join("")}
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    // =========================================================================
    // LEGACY STAGE 1 FALLBACK: VOCABULARY INTRODUCTION
    // =========================================================================
    else if (step.type === "vocab_intro") {
      const words = step.words || [];
      bodyHtml = `
        <div class="lt-stage">
          <h1 class="lt-title">${escapeHtml(step.title)}</h1>
          <p class="lt-sub">${escapeHtml(step.subtitle || "")}</p>
          <div class="lt-word-list">
            ${words
              .map(
                (w) => `
              <div class="lt-word-card">
                <div class="lt-word-top">
                  <div>
                    <div class="lt-word-en">${escapeHtml(w.word)}</div>
                    <div class="lt-word-ipa">${escapeHtml(w.ipa || "")}</div>
                  </div>
                  <button type="button" class="lt-tts-btn" data-tts-text="${escapeHtml(w.word)}" aria-label="Listen">
                    ${phIcon("speakerHigh")}
                  </button>
                </div>
                <div class="lt-word-ru">${escapeHtml(w.translation)}</div>
                <div class="lt-word-example">
                  <div class="lt-ex-en">${escapeHtml(w.example)}</div>
                  <div class="lt-ex-ru">${escapeHtml(w.example_ru)}</div>
                </div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-teach-next>${isRu ? "ПРОДОЛЖИТЬ" : "CONTINUE"}</button>`;
    }

    // =========================================================================
    // STAGE 2: INTERACTIVE GRAMMAR PATTERN SANDBOX (NO static tables!)
    // =========================================================================
    else if (step.type === "grammar_intro") {
      const rule = step.rule || {};
      const chips = step.sandbox_chips || [];
      const firstChip = chips[0] || {
        chip_label: rule.table?.[0]?.left || "",
        meaning: rule.table?.[0]?.right || "",
        example_en: rule.examples?.[0]?.en || "",
        example_ru: rule.examples?.[0]?.ru || "",
        highlight: rule.examples?.[0]?.highlight || "",
        tts_text: rule.examples?.[0]?.en || "",
      };
      const mini =
        step.mini_check ||
        (chips.length >= 2
          ? {
              prompt: isRu ? "Попробуй сам — выбери верную форму:" : "Try it yourself — pick the right form:",
              sentence: `${firstChip.meaning || firstChip.example_ru || ""} → _____`,
              translation: firstChip.example_ru || "",
              options: chips.slice(0, 2).map((c) => c.chip_label),
              expected: firstChip.chip_label,
              tip: firstChip.example_en || "",
            }
          : null);

      bodyHtml = `
        <div class="lt-stage">
          <h1 class="lt-title">${escapeHtml(rule.title || "")}</h1>
          <p class="lt-sub">${isRu ? "Нажимай на плашки, чтобы услышать правило вживую, и выбери ответ ниже:" : "Tap the chips to hear the pattern live, then pick the right answer below:"}</p>

          <div class="sc-toggle-group" role="group" aria-label="${isRu ? "Формы правила" : "Pattern forms"}">
            ${chips
              .map(
                (ch, i) => `
              <button type="button" class="sc-toggle-chip ${i === 0 ? "is-active is-explored" : ""}" data-gsb-chip="${i}">
                ${escapeHtml(ch.chip_label)}
              </button>`
              )
              .join("")}
          </div>

          <div class="sc-sandbox-stage" id="gsb-stage">
            <div class="sc-sandbox-meaning" id="gsb-meaning">${escapeHtml(firstChip.meaning || "")}</div>
            <div class="sc-sandbox-en" id="gsb-en">${highlightSubstring(firstChip.example_en, firstChip.highlight)}</div>
            <div class="sc-sandbox-ru" id="gsb-ru">${escapeHtml(firstChip.example_ru || "")}</div>
            <button type="button" class="sc-mini-audio" id="gsb-audio" data-tts-text="${escapeHtml(firstChip.tts_text || firstChip.example_en)}" aria-label="${isRu ? "Озвучить пример" : "Listen"}">
              ${phIcon("speakerHigh")}
            </button>
          </div>

          ${
            mini
              ? `
            <div class="sc-mini-check" id="gsb-mini-check">
              <div class="sc-mini-check-title">${escapeHtml(mini.prompt)}</div>
              <div class="sc-mini-check-sent" id="gsb-mc-sent">${escapeHtml(mini.sentence).replace("_____", `<span class="le-blank-slot" id="gsb-mc-slot">_____</span>`)}</div>
              <div class="sc-mini-check-ru">${escapeHtml(mini.translation || "")}</div>
              <div class="sc-mini-check-opts">
                ${(mini.options || [])
                  .map(
                    (o) => `<button type="button" class="sc-mini-opt" data-gsb-opt="${escapeHtml(o)}">${escapeHtml(o)}</button>`
                  )
                  .join("")}
              </div>
              <div class="sc-mini-check-fb hidden" id="gsb-mc-fb" role="status" aria-live="polite"></div>
            </div>
          `
              : ""
          }
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="gsb-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    // =========================================================================
    // STAGE 3: INTERACTIVE LIVE DIALOGUE PICK (Zero dry static text!)
    // =========================================================================
    else if (step.type === "context_demo") {
      const pick = step.interactive_pick;
      if (pick) {
        bodyHtml = `
          <div class="lt-stage">
            <h1 class="lt-title">${escapeHtml(step.title || "")}</h1>
            <p class="lt-sub">${escapeHtml(step.subtitle || "")}</p>

            <div class="le-chat-box">
              <div class="le-chat-head">
                <img src="${escapeHtml(pick.avatar || "./assets/avatars/avatar_1.png")}" alt="" width="40" height="40" class="le-chat-ava" />
                <div style="flex:1">
                  <div class="le-chat-name">${escapeHtml(pick.speaker_name || "Friend")}</div>
                  <div class="le-chat-status">${isRu ? "в сети" : "online"}</div>
                </div>
                <button type="button" class="lt-tts-btn is-sm" data-tts-text="${escapeHtml(pick.speaker_a || "")}" aria-label="${isRu ? "Послушать реплику" : "Listen"}">
                  ${phIcon("speakerHigh")}
                </button>
              </div>
              <div class="le-chat-msgs" id="ctx-chat-msgs">
                <div class="le-chat-bubble">
                  <div class="le-chat-en">${escapeHtml(pick.speaker_a || "")}</div>
                  ${pick.speaker_a_ru ? `<div class="le-chat-ru">${escapeHtml(pick.speaker_a_ru)}</div>` : ""}
                </div>
              </div>
            </div>

            <div class="sc-ctx-prompt">${isRu ? "Выбери живой ответ:" : "Pick the natural reply:"}</div>
            <div class="le-options-list" id="ctx-pick-opts">
              ${(pick.options || [])
                .map(
                  (o, idx) => `
                <button type="button" class="le-option-btn" data-ctx-opt="${escapeHtml(o)}">
                  <span class="le-opt-idx">${idx + 1}</span>
                  <span class="le-opt-text">${escapeHtml(o)}</span>
                </button>`
                )
                .join("")}
            </div>
            <div class="lt-demo-why hidden" id="ctx-why-box" style="margin-top:12px" role="status" aria-live="polite"></div>
          </div>
        `;
        footerHtml = isReviewingPast
          ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
          : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-teach-next id="ctx-next-btn" disabled>${isRu ? "ДАЛЕЕ" : "CONTINUE"}</button>`;
      } else {
        bodyHtml = `
          <div class="lt-stage">
            <h1 class="lt-title">${escapeHtml(step.title || "")}</h1>
            <p class="lt-sub">${escapeHtml(step.subtitle || "")}</p>
            <div class="lt-demo-list">
              ${(step.situations || [])
                .map(
                  (sit) => `
                <div class="lt-demo-card">
                  <div class="lt-demo-badge">${escapeHtml(sit.badge || "")}</div>
                  <div class="lt-demo-main-line">
                    <div style="flex:1">
                      <div class="lt-ex-en">${highlightSubstring(sit.en, sit.highlight)}</div>
                      <div class="lt-ex-ru">${escapeHtml(sit.ru || "")}</div>
                    </div>
                    <button type="button" class="lt-tts-btn is-sm" data-tts-text="${escapeHtml(sit.en)}" aria-label="Listen">
                      ${phIcon("speakerHigh")}
                    </button>
                  </div>
                  <div class="lt-demo-why"><strong>${isRu ? "Почему так:" : "Why:"}</strong> ${escapeHtml(sit.why || "")}</div>
                </div>`
                )
                .join("")}
            </div>
          </div>
        `;
        footerHtml = isReviewingPast
          ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
          : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-teach-next>${isRu ? "ПЕРЕЙТИ К ПРАКТИКЕ" : "START PRACTICE"}</button>`;
      }
    }

    // =========================================================================
    // STAGE 4: 2x2 ILLUSTRATED PICTURE CARDS (Duolingo frame_03 layout!)
    // =========================================================================
    else if (step.type === "image_choice") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <div class="duo-word-audio-row">
            <button type="button" class="duo-audio-sq" data-tts-text="${escapeHtml(step.tts_text || step.target_word)}" aria-label="Listen">
              ${phIcon("speakerHigh")}
            </button>
            <span class="duo-target-word">${buildDottedSpeechTokens(step.target_word, step.word_hints)}</span>
            <div class="duo-hint-popover hidden" id="word-hint-pop"></div>
          </div>
          <div class="duo-pic-grid">
            ${(step.image_options || [])
              .map(
                (opt) => `
              <button type="button" class="duo-pic-card" data-opt-val="${escapeHtml(opt.value)}">
                <img src="${escapeHtml(opt.image)}" alt="${escapeHtml(opt.label)}" class="duo-pic-img" />
                <span class="duo-pic-label">${escapeHtml(opt.label)}</span>
              </button>
            `
              )
              .join("")}
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    // =========================================================================
    // STAGE 5: NOTEBOOK-LINE SENTENCE BUILDER + CAPYBARA SPEECH BUBBLE (frame_06 / frame_28!)
    // =========================================================================
    else if (step.type === "sentence_builder") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <div class="duo-character-row">
            <img src="./assets/mascot/capybara_master.png" alt="Capybara" class="duo-char-img" data-safe-mascot />
            <div class="duo-speech-bubble">
              ${
                step.tts_text
                  ? `<button type="button" class="duo-bubble-audio" data-tts-text="${escapeHtml(step.tts_text)}" aria-label="Listen">${phIcon("speakerHigh")}</button>`
                  : ""
              }
              <div class="duo-bubble-text">${buildDottedSpeechTokens(step.source_text || "", step.word_hints)}</div>
              <div class="duo-hint-popover hidden" id="word-hint-pop"></div>
            </div>
          </div>

          <!-- Ruled Notebook Answer Lines -->
          <div class="duo-notebook-lines" id="builder-tray"></div>

          <!-- Non-Shifting Word Bank (ghost slots stay in place when chips move!) -->
          <div class="duo-word-bank" id="builder-bank">
            ${(step.word_bank || [])
              .map(
                (tok, idx) => `
              <span class="duo-bank-slot" data-slot-idx="${idx}">
                <button type="button" class="le-chip" data-bank-idx="${idx}" data-tok="${escapeHtml(tok)}">${escapeHtml(tok)}</button>
              </span>
            `
              )
              .join("")}
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    // =========================================================================
    // STAGE 5: SELF-TYPED ACTIVE RECALL (type_word)
    // =========================================================================
    else if (step.type === "type_word") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <div class="duo-character-row">
            <img src="./assets/mascot/capybara_thinking.png" alt="Capybara" class="duo-char-img" data-safe-mascot />
            <div class="duo-speech-bubble">
              <div class="duo-bubble-text">${escapeHtml(step.source_text || "")}</div>
            </div>
          </div>
          ${
            step.context_sentence
              ? `<div class="le-source-card" style="margin-bottom:12px"><div class="le-blank-sentence">${escapeHtml(step.context_sentence)}</div></div>`
              : ""
          }
          <div class="duo-type-box">
            <input
              type="text"
              id="type-word-input"
              class="duo-type-input"
              autocomplete="off"
              autocapitalize="none"
              spellcheck="false"
              placeholder="${escapeHtml(step.hint_pattern || (isRu ? "Введи слово по-английски..." : "Type the answer..."))}"
            />
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    // =========================================================================
    // STAGE 4: MATCH PAIRS
    // =========================================================================
    else if (step.type === "match_pairs") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <p class="le-subhint">${isRu ? "Нажми на слово слева и его перевод справа" : "Tap a word on the left and its match on the right"}</p>
          <div class="le-pairs-grid">
            <div class="le-pairs-col">
              ${(step.left_items || [])
                .map(
                  (it) =>
                    `<button type="button" class="le-pair-btn" data-pair-side="left" data-pair-id="${escapeHtml(it.id)}">${escapeHtml(it.text)}</button>`
                )
                .join("")}
            </div>
            <div class="le-pairs-col">
              ${(step.right_items || [])
                .map(
                  (it) =>
                    `<button type="button" class="le-pair-btn" data-pair-side="right" data-pair-id="${escapeHtml(it.id)}" data-pair-text="${escapeHtml(it.text)}">${escapeHtml(it.text)}</button>`
                )
                .join("")}
            </div>
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<div class="le-pairs-progress" id="pairs-progress">${isRu ? "Соедини все 4 пары" : "Match all pairs"}</div>`;
    }

    // =========================================================================
    // STANDARD CHOICE EXERCISES
    // =========================================================================
    else {
      let stimulusHtml = "";

      if (step.type === "image_word") {
        stimulusHtml = `
          <div class="le-image-box">
            <img src="${escapeHtml(step.image || "./assets/cards/happy_family.png")}" alt="Illustration" class="le-img" />
            ${step.caption_hint ? `<div class="le-img-caption">${escapeHtml(step.caption_hint)}</div>` : ""}
          </div>
        `;
      } else if (step.type === "listening_choice") {
        stimulusHtml = `
          <div class="duo-listen-row">
            <button type="button" class="duo-listen-btn is-normal" data-tts-text="${escapeHtml(step.tts_text || "")}" aria-label="${isRu ? "Послушать" : "Listen"}">
              ${phIcon("speakerHigh")}
            </button>
            <button type="button" class="duo-listen-btn is-slow" data-tts-slow="${escapeHtml(step.tts_text || "")}" aria-label="${isRu ? "Послушать медленно" : "Listen slowly"}">
              ${phIcon("turtle")}
            </button>
          </div>
        `;
      } else if (step.type === "fill_blank") {
        stimulusHtml = `
          <div class="le-source-card">
            <div class="le-blank-sentence" id="fill-blank-preview">${escapeHtml(step.sentence || "").replace(
              "_____",
              `<span class="le-blank-slot" id="fill-blank-slot">_____</span>`
            )}</div>
            ${step.translation ? `<div class="le-blank-ru">${escapeHtml(step.translation)}</div>` : ""}
          </div>
        `;
      } else if (step.type === "chat_dialogue") {
        stimulusHtml = `
          <div class="le-chat-box">
            <div class="le-chat-head">
              <img src="${escapeHtml(step.avatar || "./assets/avatars/avatar_1.png")}" alt="" class="le-chat-ava" />
              <div>
                <div class="le-chat-name">${escapeHtml(step.contact || "Friend")}</div>
                <div class="le-chat-status">${escapeHtml(step.status || (isRu ? "в сети" : "online"))}</div>
              </div>
            </div>
            <div class="le-chat-msgs">
              ${(step.messages || [])
                .map(
                  (m) => `
                <div class="le-chat-bubble">
                  <div class="le-chat-en">${escapeHtml(m.text)}</div>
                  ${m.ru ? `<div class="le-chat-ru">${escapeHtml(m.ru)}</div>` : ""}
                </div>
              `
                )
                .join("")}
            </div>
          </div>
        `;
      } else if (step.type === "error_correction") {
        stimulusHtml = `
          <div class="le-error-card">
            <div class="le-error-label">${isRu ? "Предложение с ошибкой" : "Sentence with a mistake"}</div>
            <div class="le-error-sentence">${highlightSubstring(step.broken_sentence || "", step.wrong_part || "")}</div>
          </div>
        `;
      } else if (step.tts_text || step.source_text) {
        stimulusHtml = `
          <div class="duo-character-row">
            <img src="./assets/mascot/capybara_wave.png" alt="Capybara" class="duo-char-img" data-safe-mascot />
            <div class="duo-speech-bubble">
              ${
                step.tts_text && step.type !== "translate_ru_en"
                  ? `<button type="button" class="duo-bubble-audio" data-tts-text="${escapeHtml(step.tts_text)}" aria-label="Listen">${phIcon("speakerHigh")}</button>`
                  : ""
              }
              <div class="duo-bubble-text">${buildDottedSpeechTokens(step.source_text || step.tts_text || "", step.word_hints)}</div>
              <div class="duo-hint-popover hidden" id="word-hint-pop"></div>
            </div>
          </div>
        `;
      }

      const headingPrompt =
        step.type === "listening_choice"
          ? isRu
            ? "Что ты слышишь?"
            : "What do you hear?"
          : step.prompt;

      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(headingPrompt)}</h2>
          ${stimulusHtml}
          <div class="le-options-list">
            ${(step.options || [])
              .map(
                (opt, i) => `
              <button type="button" class="le-option-btn" data-opt-val="${escapeHtml(opt)}">
                <span class="le-opt-idx">${String.fromCharCode(65 + i)}</span>
                <span class="le-opt-text">${escapeHtml(opt)}</span>
              </button>
            `
              )
              .join("")}
          </div>
        </div>
      `;
      footerHtml = isReviewingPast
        ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-return-active><span>${isRu ? "Вернуться к текущему шагу" : "Back to current step"}</span>${phIcon("arrowRight")}</button>`
        : `<button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>${isRu ? "ПРОВЕРИТЬ" : "CHECK"}</button>`;
    }

    container.innerHTML = `
      <div class="lesson-shell">
        <div class="lesson-topbar">
          <button type="button" class="lesson-close-btn" data-lesson-close aria-label="Close">${phIcon("xBold")}</button>
          ${
            viewIdx > 0
              ? `<button type="button" class="lesson-back-step-btn" data-step-prev title="${isRu ? "Вернуться к предыдущему шагу / объяснению" : "Previous step"}">${phIcon("arrowLeft")}</button>`
              : ""
          }
          <div class="lesson-prog-wrap">
            ${comboStreak >= 3 ? `<span class="duo-combo-tag">${comboStreak} ${isRu ? "ПОДРЯД" : "IN A ROW"}</span>` : ""}
            <div class="lesson-prog-track">
              <div class="lesson-prog-fill ${isGoldenBar ? "is-gold" : ""}" style="width:${pct}%"></div>
            </div>
          </div>
          ${
            session.reference
              ? `<button type="button" class="lesson-notes-btn" data-open-notes title="${isRu ? "Конспект слов и правил" : "Notes"}">${phIcon("bookOpen")}</button>`
              : `<span class="lesson-step-counter tabular">${viewIdx + 1}/${steps.length}</span>`
          }
        </div>

        <div class="lesson-meta-bar">
          <span class="lesson-stage-pill ${badge.cls}">${escapeHtml(badge.text)}</span>
          <div class="lesson-meta-right">
            ${
              step.type !== "listening_choice" && !isReviewingPast && peekWords.length
                ? `<button type="button" class="sc-peek-pill-btn" data-peek-step-btn aria-label="${isRu ? "Узнать значение слова" : "Peek word meaning"}">
                     ${phIcon("lightbulb")}
                     <span>${isRu ? "Значение" : "Meaning"}</span>
                   </button>`
                : ""
            }
            ${
              isReviewingPast
                ? `<span class="lesson-review-mode-tag">${isRu ? `Просмотр ${viewIdx + 1}/${steps.length}` : `Review ${viewIdx + 1}/${steps.length}`}</span>`
                : `<span class="lesson-step-counter tabular">${viewIdx + 1}/${steps.length}</span>`
            }
          </div>
          <div class="sc-step-peek-drawer hidden" id="lesson-peek-drawer" role="status" aria-live="polite"></div>
        </div>

        <div class="lesson-body">
          ${bodyHtml}
          <div class="sc-scaffold-host" id="lesson-scaffold-host" aria-live="polite"></div>
          <div class="lesson-inline-error hidden" id="lesson-inline-error"></div>
        </div>

        <div class="lesson-footer">
          ${footerHtml}
        </div>

        <div class="lesson-feedback-host" id="lesson-feedback-host"></div>
        <div class="lp-sheet-backdrop hidden" id="lesson-ref-modal"></div>
      </div>
    `;

    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

    container.querySelector("[data-lesson-close]")?.addEventListener("click", () => {
      haptic("light");
      closePlayer(true);
    });

    // Free backward navigation to review explanations & words (NEVER skips forward past maxUnlockedIdx!)
    container.querySelector("[data-step-prev]")?.addEventListener("click", () => {
      if (viewIdx > 0) {
        haptic("selection");
        viewIdx -= 1;
        renderStep();
      }
    });

    container.querySelector("[data-return-active]")?.addEventListener("click", () => {
      haptic("selection");
      viewIdx = maxUnlockedIdx;
      renderStep();
    });

    container.querySelector("[data-open-notes]")?.addEventListener("click", () => {
      haptic("light");
      openReferenceOverlay(null);
    });

    // On-demand Floating Tap-to-Peek Popover (ZERO layout shift! Available EVEN DURING TESTS!)
    const peekStepBtn = container.querySelector("[data-peek-step-btn]");
    const peekStepDrawer = container.querySelector("#lesson-peek-drawer");
    peekStepBtn?.addEventListener("click", (e) => {
      e.stopPropagation();
      if (!peekStepDrawer || !peekWords.length) return;
      haptic("light");
      playTapPop();
      const wasHidden = peekStepDrawer.classList.contains("hidden");
      if (wasHidden) {
        stepHintsUsed += 1;
        peekStepDrawer.innerHTML = peekWords
          .map(
            (pw) => `
            <div class="sc-peek-row">
              <div style="flex:1;min-width:0">
                <div class="sc-peek-row-w"><strong>${escapeHtml(pw.word)}</strong> ${pw.ipa ? `<span class="gb-w-ipa">${escapeHtml(pw.ipa)}</span>` : ""} — ${escapeHtml(pw.translation)}</div>
                ${pw.example ? `<div class="sc-peek-row-ex">${escapeHtml(pw.example)}</div>` : ""}
              </div>
              <button type="button" class="lt-tts-btn is-sm" data-peek-tts="${escapeHtml(pw.word)}" aria-label="${isRu ? "Послушать" : "Listen"}">${phIcon("speakerHigh")}</button>
            </div>`
          )
          .join("");
        peekStepDrawer.querySelectorAll("[data-peek-tts]").forEach((tb) => {
          tb.addEventListener("click", (ev) => {
            ev.stopPropagation();
            if (state.bootstrap.user.tts_enabled !== false) speakText(tb.dataset.peekTts, step.tts_lang || targetLang, tb);
          });
        });
        if (peekWords[0]?.word && state.bootstrap.user.tts_enabled !== false) {
          speakText(peekWords[0].word, step.tts_lang || targetLang, null);
        }
        peekStepDrawer.classList.remove("hidden");
      } else {
        peekStepDrawer.classList.add("hidden");
      }
    });
    // Dismiss floating popovers cleanly when tapping anywhere else (zero layout shift!)
    container.querySelector(".lesson-shell")?.addEventListener("click", (e) => {
      if (peekStepDrawer && !peekStepDrawer.classList.contains("hidden") && !e.target.closest("[data-peek-step-btn], #lesson-peek-drawer")) {
        peekStepDrawer.classList.add("hidden");
      }
      const wPop = container.querySelector("#word-hint-pop");
      if (wPop && !wPop.classList.contains("hidden") && !e.target.closest(".duo-dotted-word, #word-hint-pop")) {
        wPop.classList.add("hidden");
      }
    });

    // Interactive Grammar Pattern Sandbox wiring (Stage 2)
    if (step.type === "grammar_intro") {
      const chips = step.sandbox_chips || [];
      const mEl = container.querySelector("#gsb-meaning");
      const enEl = container.querySelector("#gsb-en");
      const ruEl = container.querySelector("#gsb-ru");
      const audEl = container.querySelector("#gsb-audio");
      container.querySelectorAll("[data-gsb-chip]").forEach((btn) => {
        btn.addEventListener("click", () => {
          haptic("selection");
          const ch = chips[Number(btn.dataset.gsbChip)];
          if (!ch) return;
          container.querySelectorAll("[data-gsb-chip]").forEach((b) => b.classList.toggle("is-active", b === btn));
          btn.classList.add("is-explored");
          if (mEl) mEl.textContent = ch.meaning || "";
          if (enEl) enEl.innerHTML = highlightSubstring(ch.example_en, ch.highlight);
          if (ruEl) ruEl.textContent = ch.example_ru || "";
          if (audEl) audEl.dataset.ttsText = ch.tts_text || ch.example_en;
          if (state.bootstrap.user.tts_enabled !== false) {
            speakText(ch.tts_text || ch.example_en, targetLang, null);
          }
        });
      });

      const mini =
        step.mini_check ||
        (chips.length >= 2
          ? {
              expected: chips[0]?.chip_label || "",
              sentence: `${chips[0]?.meaning || ""} → _____`,
              tip: chips[0]?.example_en || "",
            }
          : null);
      const mcSlot = container.querySelector("#gsb-mc-slot");
      const mcFb = container.querySelector("#gsb-mc-fb");
      const checkBtn = container.querySelector("#gsb-check-btn");
      let gsbPickedBtn = null;
      let gsbSolved = !mini;
      if (gsbSolved && checkBtn) {
        checkBtn.disabled = false;
        checkBtn.textContent = isRu ? "ДАЛЕЕ" : "CONTINUE";
      }
      if (mini) {
        container.querySelectorAll("[data-gsb-opt]").forEach((ob) => {
          ob.addEventListener("click", () => {
            if (gsbSolved || ob.disabled) return;
            haptic("selection");
            playTapPop();
            gsbPickedBtn = ob;
            container.querySelectorAll("[data-gsb-opt]").forEach((x) => x.classList.toggle("is-selected", x === ob));
            if (mcSlot) {
              mcSlot.textContent = ob.dataset.gsbOpt;
              mcSlot.classList.add("is-filled");
            }
            if (checkBtn) checkBtn.disabled = false;
          });
        });
      }
      checkBtn?.addEventListener("click", () => {
        if (gsbSolved) {
          haptic("medium");
          submitAndAdvance({ acknowledged: true }, { skipFeedback: true });
          return;
        }
        if (!gsbPickedBtn || !mini) return;
        const picked = gsbPickedBtn.dataset.gsbOpt;
        const ok = picked.trim().toLowerCase() === String(mini.expected || "").trim().toLowerCase();
        if (ok) {
          gsbSolved = true;
          playAnswerSfx(true);
          haptic("success");
          gsbPickedBtn.classList.remove("is-selected");
          gsbPickedBtn.classList.add("is-correct");
          container.querySelectorAll("[data-gsb-opt]").forEach((x) => {
            x.disabled = true;
          });
          if (mcFb) {
            mcFb.textContent = isRu ? `Верно! ${mini.tip || ""}` : `Spot on! ${mini.tip || ""}`;
            mcFb.className = "sc-mini-check-fb is-ok";
          }
          const spoken = String(mini.sentence || "").replace("_____", picked);
          if (spoken && !spoken.includes("→") && state.bootstrap.user.tts_enabled !== false) {
            speakText(spoken, targetLang, null);
          }
          checkBtn.classList.remove("lp-3d-btn-primary");
          checkBtn.classList.add("lp-3d-btn-success");
          checkBtn.textContent = isRu ? "ДАЛЕЕ" : "CONTINUE";
          checkBtn.disabled = false;
        } else {
          playAnswerSfx(false);
          haptic("error");
          gsbPickedBtn.classList.remove("is-selected");
          gsbPickedBtn.classList.add("is-eliminated");
          gsbPickedBtn.disabled = true;
          gsbPickedBtn = null;
          checkBtn.disabled = true;
          if (mcSlot) {
            mcSlot.textContent = "_____";
            mcSlot.classList.remove("is-filled");
          }
          if (mcFb) {
            mcFb.textContent = isRu ? `Намёк: ${mini.tip || "попробуй другой вариант!"}` : `Nudge: ${mini.tip || "try another option!"}`;
            mcFb.className = "sc-mini-check-fb is-nudge";
          }
        }
      });
    }

    // Interactive Context Dialogue Pick wiring (Stage 3)
    if (step.type === "context_demo" && step.interactive_pick) {
      const pick = step.interactive_pick;
      const whyBox = container.querySelector("#ctx-why-box");
      const nextBtn = container.querySelector("#ctx-next-btn");
      container.querySelectorAll("[data-ctx-opt]").forEach((ob) => {
        ob.addEventListener("click", () => {
          const val = ob.dataset.ctxOpt;
          const ok = val.trim().toLowerCase() === String(pick.correct || "").trim().toLowerCase();
          if (ok) {
            playAnswerSfx(true);
            haptic("success");
            ob.classList.add("is-selected");
            container.querySelectorAll("[data-ctx-opt]").forEach((x) => {
              x.disabled = true;
            });
            if (whyBox) {
              const whyText = String(pick.why || "").trim();
              const hasPraise = /^(отлично|верно|точно|супер|great|spot on|nice|correct)/i.test(whyText);
              whyBox.innerHTML = hasPraise
                ? escapeHtml(whyText)
                : `<strong>${isRu ? "Отлично!" : "Great!"}</strong> ${escapeHtml(whyText)}`;
              whyBox.classList.remove("hidden");
            }
            const chatMsgs = container.querySelector("#ctx-chat-msgs");
            if (chatMsgs && !chatMsgs.querySelector(".le-chat-bubble--user")) {
              const userBubble = document.createElement("div");
              userBubble.className = "le-chat-bubble le-chat-bubble--user";
              userBubble.innerHTML = `<div class="le-chat-en">${escapeHtml(val)} <span class="chat-reply-check">${phIcon("checkBold")}</span></div>`;
              chatMsgs.appendChild(userBubble);
            }
            if (state.bootstrap.user.tts_enabled !== false) speakText(val, targetLang, null);
            if (nextBtn) {
              nextBtn.disabled = false;
              nextBtn.classList.remove("lp-3d-btn-primary");
              nextBtn.classList.add("lp-3d-btn-success");
            }
          } else {
            playAnswerSfx(false);
            haptic("error");
            ob.classList.add("is-eliminated");
            ob.disabled = true;
            if (whyBox) {
              whyBox.innerHTML = `<strong>${isRu ? "Намёк:" : "Nudge:"}</strong> ${isRu ? "Обрати внимание на смысл реплики собеседника и выбери естественный ответ!" : "Check what the speaker asked and pick the natural reply!"}`;
              whyBox.classList.remove("hidden");
            }
          }
        });
      });
    }

    // Tappable dotted word hint tooltips (like Duolingo frame_06!)
    const popEl = container.querySelector("#word-hint-pop");
    container.querySelectorAll("[data-word-hint]").forEach((wBtn) => {
      wBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        haptic("selection");
        stepHintsUsed += 1;
        if (popEl) {
          popEl.innerHTML = `<strong>${escapeHtml(wBtn.dataset.wordRaw)}</strong> — ${escapeHtml(wBtn.dataset.wordHint)}`;
          popEl.classList.remove("hidden");
        }
        if (state.bootstrap.user.tts_enabled !== false) {
          speakText(wBtn.dataset.wordRaw, step.tts_lang || targetLang, null);
        }
      });
    });
    container.querySelector(".lesson-body")?.addEventListener("click", () => {
      popEl?.classList.add("hidden");
    });

    // TTS buttons
    container.querySelectorAll("[data-tts-text]").forEach((btn) => {
      btn.addEventListener("click", () => {
        haptic("light");
        if (state.bootstrap.user.tts_enabled !== false) {
          speakText(btn.dataset.ttsText, step.tts_lang || targetLang, btn);
        }
      });
    });
    container.querySelectorAll("[data-tts-slow]").forEach((btn) => {
      btn.addEventListener("click", () => {
        haptic("light");
        if (state.bootstrap.user.tts_enabled !== false) {
          speakText(btn.dataset.ttsSlow, step.tts_lang || targetLang, btn, { rate: 0.68 });
        }
      });
    });

    if (!isReviewingPast && step.type === "listening_choice" && step.tts_text && state.bootstrap.user.tts_enabled !== false) {
      setTimeout(() => {
        speakText(step.tts_text, step.tts_lang || targetLang, null);
      }, 220);
    }

    if (isReviewingPast) return;

    // Teach steps (Stages 1, 2, 3)
    container.querySelector("[data-teach-next]")?.addEventListener("click", () => {
      haptic("medium");
      submitAndAdvance({ acknowledged: true }, { skipFeedback: true });
    });

    // Self-typed recall (type_word)
    if (step.type === "type_word") {
      const inp = container.querySelector("#type-word-input");
      const checkBtn = container.querySelector("#lesson-check-btn");
      inp?.addEventListener("input", () => {
        if (checkBtn) checkBtn.disabled = !inp.value.trim();
      });
      inp?.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && inp.value.trim() && !checkBtn?.disabled) {
          checkBtn.disabled = true;
          submitAndAdvance(inp.value.trim());
        }
      });
      checkBtn?.addEventListener("click", () => {
        const val = inp?.value?.trim();
        if (!val) return;
        checkBtn.disabled = true;
        submitAndAdvance(val);
      });
      requestAnimationFrame(() => inp?.focus());
    }

    // Notebook-line Sentence Builder with non-shifting ghost slots
    else if (step.type === "sentence_builder") {
      const selected = [];
      const tray = container.querySelector("#builder-tray");
      const bank = container.querySelector("#builder-bank");
      const checkBtn = container.querySelector("#lesson-check-btn");

      function syncBuilder() {
        tray.innerHTML = selected
          .map(
            (item, pos) =>
              `<button type="button" class="le-chip is-placed" data-placed-pos="${pos}">${escapeHtml(item.tok)}</button>`
          )
          .join("");
        tray.querySelectorAll("[data-placed-pos]").forEach((pBtn) => {
          pBtn.addEventListener("click", () => {
            haptic("selection");
            const pos = Number(pBtn.dataset.placedPos);
            const [removed] = selected.splice(pos, 1);
            const orig = bank.querySelector(`[data-bank-idx="${removed.idx}"]`);
            if (orig) {
              orig.disabled = false;
              orig.classList.remove("is-ghosted");
            }
            syncBuilder();
          });
        });
        checkBtn.disabled = selected.length === 0;
      }

      bank.querySelectorAll("[data-bank-idx]").forEach((bBtn) => {
        bBtn.addEventListener("click", () => {
          if (bBtn.disabled) return;
          haptic("selection");
          bBtn.disabled = true;
          bBtn.classList.add("is-ghosted");
          selected.push({ idx: Number(bBtn.dataset.bankIdx), tok: bBtn.dataset.tok });
          syncBuilder();
        });
      });

      checkBtn.addEventListener("click", () => {
        if (!selected.length) return;
        checkBtn.disabled = true;
        submitAndAdvance(selected.map((s) => s.tok));
      });
    }

    // Match Pairs
    else if (step.type === "match_pairs") {
      let selLeft = null;
      let selRight = null;
      let mistakes = 0;
      const matched = {};
      const totalPairs = (step.left_items || []).length;
      const progEl = container.querySelector("#pairs-progress");

      function clearSelection() {
        selLeft?.classList.remove("is-selected");
        selRight?.classList.remove("is-selected");
        selLeft = null;
        selRight = null;
      }

      function tryMatch() {
        if (!selLeft || !selRight) return;
        const lId = selLeft.dataset.pairId;
        const rId = selRight.dataset.pairId;
        if (lId === rId) {
          playAnswerSfx(true);
          haptic("success");
          selLeft.classList.remove("is-selected");
          selRight.classList.remove("is-selected");
          selLeft.classList.add("is-matched");
          selRight.classList.add("is-matched");
          selLeft.disabled = true;
          selRight.disabled = true;
          matched[lId] = selRight.dataset.pairText || rId;
          selLeft = null;
          selRight = null;

          const count = Object.keys(matched).length;
          if (progEl) {
            progEl.textContent = `${count}/${totalPairs} ${isRu ? "пар соединено" : "pairs matched"}`;
          }
          if (count >= totalPairs) {
            submitAndAdvance({ ...matched, _mistakes: mistakes });
          }
        } else {
          mistakes += 1;
          playAnswerSfx(false);
          haptic("error");
          const a = selLeft;
          const b = selRight;
          a.classList.add("is-wrong-flash");
          b.classList.add("is-wrong-flash");
          clearSelection();
          setTimeout(() => {
            a.classList.remove("is-wrong-flash");
            b.classList.remove("is-wrong-flash");
          }, 420);
        }
      }

      container.querySelectorAll("[data-pair-side]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (btn.disabled) return;
          haptic("selection");
          if (btn.dataset.pairSide === "left") {
            selLeft?.classList.remove("is-selected");
            selLeft = btn;
            selLeft.classList.add("is-selected");
          } else {
            selRight?.classList.remove("is-selected");
            selRight = btn;
            selRight.classList.add("is-selected");
          }
          tryMatch();
        });
      });
    }

    // Choice cards (including 2x2 image_choice!)
    else {
      let chosen = null;
      const checkBtn = container.querySelector("#lesson-check-btn");
      const blankSlot = container.querySelector("#fill-blank-slot");

      container.querySelectorAll("[data-opt-val]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (isSubmitting || btn.disabled) return;
          haptic("selection");
          chosen = btn.dataset.optVal;
          container.querySelectorAll("[data-opt-val]").forEach((b) => b.classList.toggle("is-selected", b === btn));
          if (blankSlot) {
            blankSlot.textContent = chosen;
            blankSlot.classList.add("is-filled");
          }
          if (checkBtn) checkBtn.disabled = false;
        });
      });

      checkBtn?.addEventListener("click", () => {
        if (!chosen) return;
        const val = chosen;
        chosen = null;
        checkBtn.disabled = true;
        submitAndAdvance(val);
      });
    }
  }

  renderStep();
}

export async function openSectionPlacementPlayer({ container, state, sectionId, onExit }) {
  const isRu = state.bootstrap.user.ui_language === "ru";
  container.classList.remove("hidden", "is-closing");
  container.innerHTML = `<div class="lesson-shell"><div class="lesson-loading"><p>${isRu ? "Готовим проверочный тест раздела..." : "Preparing skill test..."}</p></div></div>`;

  let testData;
  try {
    testData = await api.startSectionPlacement(sectionId);
  } catch (err) {
    container.innerHTML = `<div class="lesson-shell"><div class="lesson-loading"><p>${escapeHtml(err?.message || "")}</p><button type="button" class="lp-3d-btn lp-3d-btn-primary" data-pl-close>${isRu ? "Назад" : "Back"}</button></div></div>`;
    container.querySelector("[data-pl-close]")?.addEventListener("click", () => onExit?.(false));
    return;
  }

  const steps = testData.steps || [];
  const answers = [];
  let idx = 0;

  function renderQ() {
    const step = steps[idx];
    const pct = Math.round((idx / Math.max(1, steps.length)) * 100);
    let inner = "";

    if (step.type === "type_word") {
      inner = `
        <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
        <div class="le-source-card"><div class="le-source-text">${escapeHtml(step.source_text || "")}</div></div>
        <input type="text" id="pl-type-inp" class="duo-type-input" autocomplete="off" placeholder="${isRu ? "Введи слово..." : "Type word..."}" />
      `;
    } else if (step.type === "sentence_builder") {
      inner = `
        <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
        <div class="le-source-card"><div class="le-source-text">${escapeHtml(step.source_text || "")}</div></div>
        <div class="duo-notebook-lines" id="pl-tray"></div>
        <div class="duo-word-bank" id="pl-bank">
          ${(step.word_bank || []).map((t, i) => `<span class="duo-bank-slot"><button type="button" class="le-chip" data-pl-b="${i}" data-tok="${escapeHtml(t)}">${escapeHtml(t)}</button></span>`).join("")}
        </div>
      `;
    } else if (step.type === "listening_choice") {
      inner = `
        <h2 class="le-prompt">${isRu ? "Что ты слышишь?" : "What do you hear?"}</h2>
        <div class="duo-listen-row">
          <button type="button" class="duo-listen-btn is-normal" data-pl-tts="${escapeHtml(step.tts_text || "")}" aria-label="${isRu ? "Послушать" : "Listen"}">
            ${phIcon("speakerHigh")}
          </button>
          <button type="button" class="duo-listen-btn is-slow" data-pl-tts-slow="${escapeHtml(step.tts_text || "")}" aria-label="${isRu ? "Послушать медленно" : "Listen slowly"}">
            ${phIcon("turtle")}
          </button>
        </div>
        <div class="le-options-list">
          ${(step.options || []).map((o, i) => `<button type="button" class="le-option-btn" data-pl-opt="${escapeHtml(o)}"><span class="le-opt-idx">${String.fromCharCode(65 + i)}</span><span class="le-opt-text">${escapeHtml(o)}</span></button>`).join("")}
        </div>
      `;
    } else {
      inner = `
        <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
        ${step.sentence ? `<div class="le-source-card"><div class="le-blank-sentence">${escapeHtml(step.sentence)}</div><div class="le-blank-ru">${escapeHtml(step.translation || "")}</div></div>` : ""}
        ${step.messages ? `<div class="le-source-card"><div class="le-source-text">${escapeHtml(step.messages[0]?.text || "")}</div></div>` : ""}
        <div class="le-options-list">
          ${(step.options || []).map((o, i) => `<button type="button" class="le-option-btn" data-pl-opt="${escapeHtml(o)}"><span class="le-opt-idx">${String.fromCharCode(65 + i)}</span><span class="le-opt-text">${escapeHtml(o)}</span></button>`).join("")}
        </div>
      `;
    }

    container.innerHTML = `
      <div class="lesson-shell">
        <div class="lesson-topbar">
          <button type="button" class="lesson-close-btn" data-pl-close aria-label="Close">${phIcon("xBold")}</button>
          <div class="lesson-prog-wrap"><div class="lesson-prog-track"><div class="lesson-prog-fill" style="width:${pct}%"></div></div></div>
          <span class="lesson-step-counter tabular">${idx + 1}/${steps.length}</span>
        </div>
        <div class="lesson-meta-bar"><span class="lesson-stage-pill is-checkpoint">${isRu ? "ПОДТВЕРЖДЕНИЕ НАВЫКОВ · БЕЗ ПОДСКАЗОК" : "SKILL CHECK · NO HINTS"}</span></div>
        <div class="lesson-body"><div class="le-stage">${inner}</div></div>
        <div class="lesson-footer"><button type="button" class="lp-3d-btn lp-3d-btn-primary" id="pl-next" disabled>${idx + 1 === steps.length ? (isRu ? "ЗАВЕРШИТЬ ТЕСТ" : "FINISH TEST") : (isRu ? "ДАЛЕЕ" : "NEXT")}</button></div>
      </div>
    `;

    container.querySelector("[data-pl-close]")?.addEventListener("click", () => {
      container.classList.add("hidden");
      container.innerHTML = "";
      onExit?.(false);
    });

    const plLang = step.tts_lang || (state.bootstrap.user.direction === "ru_en" ? "en" : "ru");
    container.querySelector("[data-pl-tts]")?.addEventListener("click", (e) => {
      haptic("light");
      speakText(e.currentTarget.dataset.plTts, plLang, e.currentTarget);
    });
    container.querySelector("[data-pl-tts-slow]")?.addEventListener("click", (e) => {
      haptic("light");
      speakText(e.currentTarget.dataset.plTtsSlow, plLang, e.currentTarget, { rate: 0.68 });
    });
    if (step.type === "listening_choice" && step.tts_text && state.bootstrap.user.tts_enabled !== false) {
      setTimeout(() => speakText(step.tts_text, plLang, null), 220);
    }

    let val = null;
    const nextBtn = container.querySelector("#pl-next");

    if (step.type === "type_word") {
      const inp = container.querySelector("#pl-type-inp");
      inp?.addEventListener("input", () => {
        val = inp.value.trim();
        nextBtn.disabled = !val;
      });
    } else if (step.type === "sentence_builder") {
      const sel = [];
      const tray = container.querySelector("#pl-tray");
      const bank = container.querySelector("#pl-bank");
      const sync = () => {
        tray.innerHTML = sel.map((s, p) => `<button type="button" class="le-chip is-placed" data-p="${p}">${escapeHtml(s.tok)}</button>`).join("");
        tray.querySelectorAll("[data-p]").forEach((pb) =>
          pb.addEventListener("click", () => {
            const [rem] = sel.splice(Number(pb.dataset.p), 1);
            const ob = bank.querySelector(`[data-pl-b="${rem.i}"]`);
            if (ob) { ob.disabled = false; ob.classList.remove("is-ghosted"); }
            sync();
          })
        );
        val = sel.map((s) => s.tok);
        nextBtn.disabled = sel.length === 0;
      };
      bank.querySelectorAll("[data-pl-b]").forEach((bb) =>
        bb.addEventListener("click", () => {
          bb.disabled = true;
          bb.classList.add("is-ghosted");
          sel.push({ i: Number(bb.dataset.plB), tok: bb.dataset.tok });
          sync();
        })
      );
    } else {
      container.querySelectorAll("[data-pl-opt]").forEach((ob) =>
        ob.addEventListener("click", () => {
          val = ob.dataset.plOpt;
          container.querySelectorAll("[data-pl-opt]").forEach((x) => x.classList.toggle("is-selected", x === ob));
          nextBtn.disabled = false;
        })
      );
    }

    nextBtn?.addEventListener("click", async () => {
      if (val === null) return;
      answers.push(val);
      if (idx + 1 < steps.length) {
        idx += 1;
        renderQ();
      } else {
        nextBtn.disabled = true;
        const res = await api.submitSectionPlacement(sectionId, answers);
        playAnswerSfx(Boolean(res.passed));
        container.innerHTML = `
          <div class="lesson-shell lr-shell">
            <div class="lr-scroll" style="text-align:center;padding-top:42px">
              <img src="${res.passed ? "./assets/mascot/capybara_celebrate.png" : "./assets/mascot/capybara_thinking.png"}" alt="" class="lr-mascot" />
              <h1 class="lr-title">${res.passed ? (isRu ? "Раздел открыт!" : "Section Unlocked!") : (isRu ? "Пока не хватило баллов" : "Keep Practicing")}</h1>
              <p class="lr-sub">${isRu ? `Результат: ${res.accuracy_pct}% (нужно от ${res.pass_threshold}%)` : `Score: ${res.accuracy_pct}% (need ${res.pass_threshold}%+)`}</p>
            </div>
            <div class="lr-footer">
              <button type="button" class="lp-3d-btn lp-3d-btn-primary" data-pl-finish>${isRu ? "К маршруту обучения" : "Back to Path"}</button>
            </div>
          </div>
        `;
        container.querySelector("[data-pl-finish]")?.addEventListener("click", () => {
          container.classList.add("hidden");
          container.innerHTML = "";
          onExit?.(true);
        });
      }
    });
  }

  renderQ();
}

import { api, haptic } from "../api.js?v=1796548143";
import { playAnswerSfx, speakText } from "../audio.js?v=1796548143";
import { attachSafeImgFallback, phIcon } from "../icons.js?v=1796548143";
import { escapeHtml } from "../vfx.js?v=1796548143";

/**
 * Scrollify 5-Stage Interactive Lesson Player:
 *   Stage 1: Vocabulary Introduction (word + translation + IPA + TTS + example)
 *   Stage 2: Grammar Rule Explanation (concise visual blocks + highlighted examples + contrast tip)
 *   Stage 3: 10 Diverse Interactive Exercises (never repeating formats back-to-back)
 *   Stage 4: Knowledge Checkpoint (no pre-hints, immediate post-answer feedback & error explanations)
 *   Stage 5: Lesson Results Screen (stats, learned words/rules, review tips, oranges, Capybara reaction)
 *
 * Persists every step server-side so closing mid-lesson resumes at the exact step!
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

function stepBadgeLabel(step, lessonKind, isRu) {
  if (step.is_adaptive_review) return step.adaptive_badge || (isRu ? "Повторение ошибки" : "Smart Review");
  if (lessonKind === "checkpoint") return isRu ? "Проверка знаний" : "Checkpoint";
  const map = {
    vocab_intro: isRu ? "Новые слова" : "New Words",
    grammar_intro: isRu ? "Грамматика" : "Grammar Rule",
    translate_en_ru: isRu ? "Перевод EN → RU" : "Translate",
    translate_ru_en: isRu ? "Перевод RU → EN" : "Translate",
    multiple_choice: isRu ? "Выбор варианта" : "Multiple Choice",
    sentence_builder: isRu ? "Собери предложение" : "Build Sentence",
    fill_blank: isRu ? "Заполни пропуск" : "Fill the Blank",
    match_pairs: isRu ? "Соедини пары" : "Match Pairs",
    image_word: isRu ? "Слово по картинке" : "Word by Image",
    listening_choice: isRu ? "Аудирование" : "Listening",
    chat_dialogue: isRu ? "Переписка" : "Chat Practice",
    error_correction: isRu ? "Исправь ошибку" : "Fix the Mistake",
  };
  return map[step.type] || (isRu ? "Практика" : "Practice");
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
        <p>${isRu ? "Готовим твой урок..." : "Preparing your lesson..."}</p>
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
          <h2 style="margin:8px 0 6px;font-size:20px">${isRu ? "Урок недоступен" : "Lesson Locked"}</h2>
          <p style="color:var(--text-secondary);max-width:290px;text-align:center">${escapeHtml(err?.message || "")}</p>
          <button type="button" class="lp-3d-btn lp-3d-btn-primary" style="margin-top:16px;max-width:260px" data-lesson-close>
            ${isRu ? "Вернуться к карте" : "Back to Path"}
          </button>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    container.querySelector("[data-lesson-close]")?.addEventListener("click", () => closePlayer(false));
    return;
  }

  const steps = session.steps || [];
  let currentIdx = Math.min(Math.max(0, Number(session.current_step_index || 0)), Math.max(0, steps.length - 1));
  let isSubmitting = false;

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
          <p>${isRu ? "Подсчитываем результаты..." : "Calculating your results..."}</p>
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
              ${isRu ? "К карте обучения" : "Back to Path"}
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

    if (res.passed) {
      playAnswerSfx(true);
      haptic("success");
    } else {
      playAnswerSfx(false);
      haptic("warning");
    }

    const headline = res.passed
      ? res.topic_completed
        ? isRu
          ? "Тема полностью пройдена!"
          : "Topic Completed!"
        : isRu
          ? "Урок завершён!"
          : "Lesson Complete!"
      : isRu
        ? "Нужно ещё немного практики"
        : "Almost there — let's try again";

    const subline = res.passed
      ? isRu
        ? `Отличная работа в теме «${res.topic_title}»`
        : `Great job in «${res.topic_title}»`
      : isRu
        ? `Для сдачи проверки нужно от ${res.pass_threshold}%. У тебя сейчас ${res.accuracy_pct}% — повтори ошибки и сдай с лёгкостью!`
        : `Pass threshold is ${res.pass_threshold}%. You scored ${res.accuracy_pct}% — review mistakes and retry!`;

    const wordsHtml = (res.learned_words || []).length
      ? `
        <div class="lr-section">
          <div class="lr-section-title">${isRu ? "Изученные и закреплённые слова" : "Words Practiced"}</div>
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
          <div class="lr-section-title">${isRu ? "Освоенные правила" : "Grammar Rules"}</div>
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
          <div class="lr-section-title">${isRu ? "Рекомендации по повторению" : "Review Recommendations"}</div>
          <div class="lr-recs">
            ${res.recommendations.map((rec) => `<div class="lr-rec-item">${escapeHtml(rec)}</div>`).join("")}
          </div>
        </div>`
      : "";

    const nextFocus = res.next_focus;

    container.innerHTML = `
      <div class="lesson-shell lr-shell">
        <div class="lr-scroll">
          <div class="lr-hero ${res.passed ? "is-pass" : "is-retry"}">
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
            ${isRu ? "Вернуться к карте обучения" : "Back to Learning Path"}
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

  function showFeedbackDrawer({ isCorrect, expected, explanation, onContinue }) {
    const host = container.querySelector("#lesson-feedback-host");
    if (!host) {
      onContinue();
      return;
    }
    if (isCorrect) {
      playAnswerSfx(true);
      haptic("success");
    } else {
      playAnswerSfx(false);
      haptic("error");
    }

    const mascot = isCorrect ? "./assets/mascot/capybara_celebrate.png" : "./assets/mascot/capybara_thinking.png";
    host.innerHTML = `
      <div class="lf-drawer ${isCorrect ? "is-correct" : "is-wrong"}">
        <div class="lf-head">
          <img src="${mascot}" alt="Capybara" class="lf-mascot" data-safe-mascot />
          <div style="flex:1;min-width:0">
            <div class="lf-title">
              ${
                isCorrect
                  ? isRu
                    ? "Отлично! Верный ответ"
                    : "Correct!"
                  : isRu
                    ? "Не совсем так — разберём ошибку"
                    : "Not quite — here is why"
              }
            </div>
            ${
              !isCorrect && expected
                ? `<div class="lf-expected">${isRu ? "Правильный вариант" : "Correct answer"}: <strong>${escapeHtml(expected)}</strong></div>`
                : ""
            }
          </div>
        </div>
        ${explanation ? `<p class="lf-explanation">${escapeHtml(explanation)}</p>` : ""}
        <button type="button" class="lp-3d-btn ${isCorrect ? "lp-3d-btn-success" : "lp-3d-btn-danger"}" data-lf-continue>
          ${isRu ? "Продолжить" : "Continue"}
        </button>
      </div>
    `;
    host.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    host.querySelector("[data-lf-continue]")?.addEventListener("click", () => {
      haptic("light");
      onContinue();
    });
  }

  async function submitAndAdvance(answer, { skipFeedback = false } = {}) {
    if (isSubmitting) return;
    isSubmitting = true;
    try {
      const res = await api.submitLessonStep(topicId, lessonId, currentIdx, answer);
      const proceed = () => {
        currentIdx = res.next_step_index;
        isSubmitting = false;
        if (res.is_last_step || currentIdx >= steps.length) {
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
    const step = steps[currentIdx];
    if (!step) {
      finishLesson();
      return;
    }

    const pct = Math.round(((currentIdx) / Math.max(1, steps.length)) * 100);
    const badge = stepBadgeLabel(step, session.lesson.kind, isRu);

    let bodyHtml = "";
    let footerHtml = "";

    // =========================================================================
    // STAGE 1: VOCABULARY INTRODUCTION (Teach before testing!)
    // =========================================================================
    if (step.type === "vocab_intro") {
      const words = step.words || [];
      bodyHtml = `
        <div class="lt-stage">
          <div class="lt-kicker">${escapeHtml(session.topic.title)}</div>
          <h1 class="lt-title">${escapeHtml(step.title)}</h1>
          <p class="lt-sub">${escapeHtml(step.subtitle || "")}</p>
          <div class="lt-word-list">
            ${words
              .map(
                (w, i) => `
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
      footerHtml = `
        <button type="button" class="lp-3d-btn lp-3d-btn-primary" data-teach-next>
          ${isRu ? "Запомнил, продолжить" : "Got it, continue"}
        </button>
      `;
    }

    // =========================================================================
    // STAGE 2: GRAMMAR RULE EXPLANATION (Visual blocks + highlighted examples)
    // =========================================================================
    else if (step.type === "grammar_intro") {
      const rule = step.rule || {};
      bodyHtml = `
        <div class="lt-stage">
          <div class="lt-kicker">${isRu ? "Грамматическое правило" : "Grammar Rule"}</div>
          <h1 class="lt-title">${escapeHtml(rule.title || "")}</h1>
          <p class="lt-sub">${escapeHtml(rule.summary || "")}</p>

          <div class="lt-gram-table">
            ${(rule.table || [])
              .map(
                (row) => `
              <div class="lt-gram-row">
                <span class="lt-gram-left">${escapeHtml(row.left)}</span>
                <span class="lt-gram-arrow">→</span>
                <span class="lt-gram-right">${escapeHtml(row.right)}</span>
              </div>
            `
              )
              .join("")}
          </div>

          <div class="lt-gram-examples">
            <div class="lt-gram-ex-head">${isRu ? "Примеры в предложениях" : "Examples in Context"}</div>
            ${(rule.examples || [])
              .map(
                (ex) => `
              <div class="lt-gram-ex-card">
                <div style="flex:1;min-width:0">
                  <div class="lt-ex-en">${highlightSubstring(ex.en, ex.highlight)}</div>
                  <div class="lt-ex-ru">${escapeHtml(ex.ru)}</div>
                </div>
                <button type="button" class="lt-tts-btn is-sm" data-tts-text="${escapeHtml(ex.en)}" aria-label="Listen">
                  ${phIcon("speakerHigh")}
                </button>
              </div>
            `
              )
              .join("")}
          </div>

          ${
            rule.contrast_tip
              ? `<div class="lt-tip-box">
                   <div class="lt-tip-icon">${phIcon("lightbulb")}</div>
                   <div class="lt-tip-text">${escapeHtml(rule.contrast_tip)}</div>
                 </div>`
              : ""
          }
        </div>
      `;
      footerHtml = `
        <button type="button" class="lp-3d-btn lp-3d-btn-primary" data-teach-next>
          ${isRu ? "Понятно, к практике" : "Understood, let's practice"}
        </button>
      `;
    }

    // =========================================================================
    // EXERCISE: SENTENCE BUILDER (Word Bank Chips -> Answer Tray)
    // =========================================================================
    else if (step.type === "sentence_builder") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <div class="le-source-card">
            <div class="le-source-text">${escapeHtml(step.source_text || "")}</div>
          </div>
          <div class="le-builder-tray" id="builder-tray">
            <span class="le-tray-placeholder">${isRu ? "Нажимай на слова ниже, чтобы собрать предложение" : "Tap words below to build the sentence"}</span>
          </div>
          <div class="le-word-bank" id="builder-bank">
            ${(step.word_bank || [])
              .map(
                (tok, idx) =>
                  `<button type="button" class="le-chip" data-bank-idx="${idx}" data-tok="${escapeHtml(tok)}">${escapeHtml(tok)}</button>`
              )
              .join("")}
          </div>
          <button type="button" class="le-clear-btn hidden" id="builder-clear">${isRu ? "Очистить" : "Clear"}</button>
        </div>
      `;
      footerHtml = `
        <button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>
          ${isRu ? "Проверить" : "Check"}
        </button>
      `;
    }

    // =========================================================================
    // EXERCISE: MATCH PAIRS (Left Column <-> Right Column)
    // =========================================================================
    else if (step.type === "match_pairs") {
      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
          <p class="le-subhint">${isRu ? "Выбери слово слева, затем его перевод справа" : "Tap a word on the left, then its match on the right"}</p>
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
      footerHtml = `<div class="le-pairs-progress" id="pairs-progress">${isRu ? "Соедини все пары" : "Match all pairs"}</div>`;
    }

    // =========================================================================
    // EXERCISE: CHOICE-BASED (translate_en_ru, translate_ru_en, multiple_choice,
    // fill_blank, image_word, listening_choice, chat_dialogue, error_correction)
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
          <div class="le-listen-box">
            <button type="button" class="le-listen-big" data-tts-text="${escapeHtml(step.tts_text || "")}">
              ${phIcon("speakerHigh")}
              <span>${isRu ? "Послушать" : "Listen"}</span>
            </button>
            <button type="button" class="le-listen-slow" data-tts-slow="${escapeHtml(step.tts_text || "")}">
              ${isRu ? "Медленно 0.75×" : "Slow 0.75×"}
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
          <div class="le-source-card is-row">
            <div class="le-source-text">${escapeHtml(step.source_text || step.tts_text || "")}</div>
            ${
              step.tts_text && step.type !== "translate_ru_en"
                ? `<button type="button" class="lt-tts-btn" data-tts-text="${escapeHtml(step.tts_text)}" aria-label="Listen">${phIcon("speakerHigh")}</button>`
                : ""
            }
          </div>
        `;
      }

      bodyHtml = `
        <div class="le-stage">
          <h2 class="le-prompt">${escapeHtml(step.prompt)}</h2>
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
      footerHtml = `
        <button type="button" class="lp-3d-btn lp-3d-btn-primary" id="lesson-check-btn" disabled>
          ${isRu ? "Проверить" : "Check"}
        </button>
      `;
    }

    container.innerHTML = `
      <div class="lesson-shell">
        <div class="lesson-topbar">
          <button type="button" class="lesson-close-btn" data-lesson-close aria-label="Close">✕</button>
          <div class="lesson-prog-track">
            <div class="lesson-prog-fill" style="width:${pct}%"></div>
          </div>
          <span class="lesson-step-counter tabular">${currentIdx + 1}/${steps.length}</span>
        </div>

        <div class="lesson-stage-pill ${step.is_adaptive_review ? "is-adaptive" : ""} ${session.lesson.kind === "checkpoint" ? "is-checkpoint" : ""}">
          ${escapeHtml(badge)}
        </div>

        <div class="lesson-body">
          ${bodyHtml}
          <div class="lesson-inline-error hidden" id="lesson-inline-error"></div>
        </div>

        <div class="lesson-footer">
          ${footerHtml}
        </div>

        <div class="lesson-feedback-host" id="lesson-feedback-host"></div>
      </div>
    `;

    // Close button preserves server-side mid-lesson progress automatically!
    container.querySelector("[data-lesson-close]")?.addEventListener("click", () => {
      haptic("light");
      closePlayer(true);
    });

    // TTS buttons (normal + slow)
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
        try {
          if (window.speechSynthesis) {
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance(btn.dataset.ttsSlow);
            u.lang = (step.tts_lang || targetLang) === "ru" ? "ru-RU" : "en-US";
            u.rate = 0.72;
            window.speechSynthesis.speak(u);
            return;
          }
        } catch {
          // fallback
        }
        speakText(btn.dataset.ttsSlow, step.tts_lang || targetLang, btn);
      });
    });

    // Auto-play audio once on listening exercises if TTS is enabled
    if (step.type === "listening_choice" && step.tts_text && state.bootstrap.user.tts_enabled !== false) {
      setTimeout(() => {
        speakText(step.tts_text, step.tts_lang || targetLang, null);
      }, 220);
    }

    // Teach steps
    container.querySelector("[data-teach-next]")?.addEventListener("click", () => {
      haptic("medium");
      submitAndAdvance({ acknowledged: true }, { skipFeedback: true });
    });

    // Sentence Builder interaction
    if (step.type === "sentence_builder") {
      const selected = [];
      const tray = container.querySelector("#builder-tray");
      const bank = container.querySelector("#builder-bank");
      const clearBtn = container.querySelector("#builder-clear");
      const checkBtn = container.querySelector("#lesson-check-btn");

      function syncBuilder() {
        if (!selected.length) {
          tray.innerHTML = `<span class="le-tray-placeholder">${isRu ? "Нажимай на слова ниже, чтобы собрать предложение" : "Tap words below to build the sentence"}</span>`;
          clearBtn.classList.add("hidden");
          checkBtn.disabled = true;
        } else {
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
              if (orig) orig.disabled = false;
              syncBuilder();
            });
          });
          clearBtn.classList.remove("hidden");
          checkBtn.disabled = false;
        }
      }

      bank.querySelectorAll("[data-bank-idx]").forEach((bBtn) => {
        bBtn.addEventListener("click", () => {
          haptic("selection");
          bBtn.disabled = true;
          selected.push({ idx: Number(bBtn.dataset.bankIdx), tok: bBtn.dataset.tok });
          syncBuilder();
        });
      });

      clearBtn.addEventListener("click", () => {
        haptic("light");
        selected.length = 0;
        bank.querySelectorAll("[data-bank-idx]").forEach((b) => (b.disabled = false));
        syncBuilder();
      });

      checkBtn.addEventListener("click", () => {
        if (!selected.length) return;
        checkBtn.disabled = true;
        submitAndAdvance(selected.map((s) => s.tok));
      });
    }

    // Match Pairs interaction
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

    // Standard option selection + Check button
    else if (step.type !== "vocab_intro" && step.type !== "grammar_intro") {
      let chosen = null;
      const checkBtn = container.querySelector("#lesson-check-btn");
      const blankSlot = container.querySelector("#fill-blank-slot");

      container.querySelectorAll("[data-opt-val]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (isSubmitting) return;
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
        checkBtn.disabled = true;
        submitAndAdvance(chosen);
      });
    }
  }

  renderStep();
}

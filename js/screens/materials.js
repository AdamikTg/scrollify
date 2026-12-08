import { api, haptic } from "../api.js?v=1796738671";
import { speakText } from "../audio.js?v=1796738671";
import { attachSafeImgFallback, phIcon, topicIllustrationUrl } from "../icons.js?v=1796738671";
import { escapeHtml } from "../vfx.js?v=1796738671";

/**
 * Scrollify Sequential Learning Path ("Материалы"):
 * - Clean white Duolingo-inspired split Unit Header Bar (dark crisp text + Guidebook button)
 * - Winding S-curve path of individual 3D tactile Lesson Pucks (completed, current with anchored
 *   speech-bubble popover, available, needs_review, locked with padlock)
 * - Friendly Capybara mascot alongside the winding path
 * - Diagnostic-aware "Перескочить сюда" Section Skill Confirmation Test
 */

const WINDING_X = [0, -44, -68, -42, 0, 44, 68, 42];

function puckIconName(kind, state) {
  if (state === "locked") return "lockSimpleFill";
  if (state === "completed") return "checkBold";
  if (state === "needs_review") return "arrowsClockwise";
  if (kind === "vocab") return "bookOpen";
  if (kind === "grammar") return "lightbulb";
  if (kind === "checkpoint") return "sealCheckFill";
  if (kind === "dialogue") return "chatCircle";
  return "starFill";
}

export async function renderMaterialsScreen({
  container,
  state,
  t,
  signal = undefined,
  isStale = null,
  onStartLesson,
  onStartPlacement,
}) {
  const pathData = await api.getLearnPath({ signal });
  if (isStale?.()) return () => {};

  const u = state.bootstrap.user;
  const isRu = u.ui_language === "ru";
  const targetLang = u.direction === "ru_en" ? "en" : "ru";
  const sections = pathData.sections || [];
  const summary = pathData.adaptive_summary || {};
  const dueTotal = Number(summary.due_words_count || 0) + Number(summary.due_rules_count || 0);

  // Index lessons & guidebooks for instant lookup
  const lessonIndex = new Map();
  const guidebookIndex = new Map();
  sections.forEach((sec) => {
    guidebookIndex.set(sec.id, { ...sec.guidebook, accent: sec.accent, order: sec.order });
    (sec.topics || []).forEach((tp) => {
      (tp.lessons || []).forEach((les, idx) => {
        lessonIndex.set(`${tp.id}::${les.id}`, {
          sec,
          tp,
          les,
          idxInTopic: idx + 1,
          totalInTopic: tp.lessons.length,
          offset: 0,
        });
      });
    });
  });

  // Default open popover = current active lesson!
  let openKey = pathData.current_focus
    ? `${pathData.current_focus.topic_id}::${pathData.current_focus.lesson_id}`
    : null;

  let globalStep = 0;

  const sectionsHtml = sections
    .map((sec) => {
      // Flatten all lessons of this section along a clean winding path, grouped visually with subtle topic dividers
      const topics = sec.topics || [];
      const topicBlocksHtml = topics
        .map((tp, tIdx) => {
          const lessons = tp.lessons || [];
          const pucksHtml = lessons
            .map((les, lIdx) => {
              const offset = WINDING_X[globalStep % WINDING_X.length];
              globalStep += 1;
              const key = `${tp.id}::${les.id}`;
              const indexed = lessonIndex.get(key);
              if (indexed) indexed.offset = offset;
              const isOpen = key === openKey;
              const st = les.state; // completed | current | available | needs_review | locked

              // Show friendly Capybara mascot beside the path every few nodes (like Duolingo characters!)
              const showMascot = lIdx === 2 && st !== "current";
              const mascotSide = offset <= 0 ? "is-right" : "is-left";
              const mascotSrc =
                tp.state === "completed"
                  ? "./assets/mascot/capybara_celebrate.png"
                  : st === "locked"
                    ? "./assets/mascot/capybara_sleepy.png"
                    : "./assets/mascot/capybara_wave.png";

              const ringPct =
                st === "completed"
                  ? 100
                  : les.can_resume
                    ? Math.round((les.resume_step / Math.max(1, les.total_steps)) * 100)
                    : st === "current"
                      ? 18
                      : 0;
              const r = 39;
              const circ = +(2 * Math.PI * r).toFixed(1);
              const dashOff = +(circ * (1 - ringPct / 100)).toFixed(1);

              return `
                <div class="duo-node-slot">
                  ${
                    showMascot
                      ? `<div class="duo-side-mascot ${mascotSide}" aria-hidden="true">
                           <img src="${mascotSrc}" alt="" data-safe-mascot loading="lazy" />
                         </div>`
                      : ""
                  }
                  <div class="duo-node-wrap" style="--nx:${offset}px;--sec-accent:${sec.accent}" data-node-wrap="${escapeHtml(key)}">
                    ${
                      st === "current" && !isOpen
                        ? `<div class="duo-float-tag">${isRu ? "НАЧАТЬ" : "START"}</div>`
                        : st === "needs_review" && !isOpen
                          ? `<div class="duo-float-tag is-review">${isRu ? "ПОВТОРИТЬ" : "REVIEW"}</div>`
                          : ""
                    }
                    <button
                      type="button"
                      class="duo-puck is-${st} ${les.kind === "checkpoint" ? "is-checkpoint" : ""}"
                      data-puck-key="${escapeHtml(key)}"
                      aria-label="${escapeHtml(tp.title)} — ${escapeHtml(les.title)}"
                    >
                      ${
                        st === "current" || les.can_resume
                          ? `<svg class="duo-puck-ring" viewBox="0 0 88 88" aria-hidden="true">
                               <circle class="duo-ring-track" cx="44" cy="44" r="${r}" />
                               <circle class="duo-ring-prog" cx="44" cy="44" r="${r}" stroke-dasharray="${circ}" stroke-dashoffset="${dashOff}" />
                             </svg>`
                          : ""
                      }
                      <span class="duo-puck-face">
                        ${phIcon(puckIconName(les.kind, st))}
                      </span>
                    </button>
                  </div>
                  <div class="duo-popover-slot" data-popover-slot="${escapeHtml(key)}"></div>
                </div>
              `;
            })
            .join("");

          return `
            <div class="duo-topic-cluster">
              <div class="duo-topic-chip ${tp.state === "locked" ? "is-locked" : ""}">
                <img src="${topicIllustrationUrl(tp.icon_key)}" alt="" class="duo-topic-chip-ic" data-topic-img="${escapeHtml(tp.icon_key)}" />
                <span>${escapeHtml(tp.title)}</span>
                ${
                  tp.state === "needs_review"
                    ? `<span class="duo-review-dot" title="${isRu ? "Требует повторения" : "Needs review"}">${isRu ? "Повторить" : "Review"}</span>`
                    : `<span class="duo-topic-chip-cnt tabular">${tp.completed_lessons}/${tp.total_lessons}</span>`
                }
              </div>
              <div class="duo-pucks-trail">
                ${pucksHtml}
              </div>
            </div>
          `;
        })
        .join("");

      const skipBannerHtml = sec.can_skip_ahead
        ? `
          <div class="duo-jump-card ${sec.recommended_by_diagnostic ? "is-recommended" : ""}">
            <div class="duo-jump-text">
              <div class="duo-jump-title">
                ${
                  sec.recommended_by_diagnostic
                    ? isRu
                      ? "Рекомендовано по твоей диагностике!"
                      : "Recommended by your diagnostic!"
                    : isRu
                      ? "Уже знаешь предыдущий материал?"
                      : "Already know the previous material?"
                }
              </div>
              <div class="duo-jump-sub">
                ${
                  isRu
                    ? "Сдай короткую проверку без подсказок (от 80%) и открой этот раздел сразу."
                    : "Pass a quick zero-hint skill check (80%+) to unlock this section right away."
                }
              </div>
            </div>
            <button type="button" class="duo-jump-btn" style="--sec-accent:${sec.accent}" data-jump-section="${escapeHtml(sec.id)}">
              ${isRu ? "Подтвердить знания" : "Jump Here"}
            </button>
          </div>
        `
        : "";

      return `
        <section class="duo-unit is-${sec.state}" style="--sec-accent:${sec.accent}">
          <!-- Clean White Split Unit Header Bar (Crisp Dark Text + CEFR Badge + Guidebook Button) -->
          <div class="duo-unit-bar">
            <div class="duo-unit-bar-main">
              <span class="duo-unit-cefr">${escapeHtml(sec.cefr)}</span>
              <div class="duo-unit-copy">
                <div class="duo-unit-title-row">
                  <h2 class="duo-unit-title">${escapeHtml(sec.title.replace(/^Раздел\s+\d+\.\s*/i, "").replace(/^Section\s+\d+\.\s*/i, ""))}</h2>
                  <span class="duo-unit-count tabular">${sec.completed_topics}/${sec.total_topics}</span>
                </div>
                <p class="duo-unit-sub">${escapeHtml(sec.subtitle)}</p>
              </div>
            </div>
            <button
              type="button"
              class="duo-unit-guide-btn"
              data-open-guide="${escapeHtml(sec.id)}"
              aria-label="${isRu ? "Справочник раздела" : "Unit Guidebook"}"
              title="${isRu ? "Справочник слов и правил" : "Guidebook"}"
            >
              ${phIcon("bookOpen")}
            </button>
          </div>

          ${skipBannerHtml}

          <div class="duo-unit-trail">
            ${topicBlocksHtml}
          </div>
        </section>
      `;
    })
    .join("");

  container.innerHTML = `
    <div class="scroll-screen duo-path-screen screen-enter">
      <!-- Compact Duolingo-style Top Stats Bar -->
      <header class="duo-stats-bar">
        <div class="duo-course-pill">
          <span class="duo-course-dot"></span>
          <span>${escapeHtml(pathData.course_title || (isRu ? "Английский" : "Russian"))}</span>
        </div>
        <div class="duo-stats-right">
          <span class="duo-stat-item is-streak tabular" title="${isRu ? "Серия верных ответов" : "Streak"}">
            ${phIcon("flameFill")}<span>${u.current_streak || 0}</span>
          </span>
          <span class="duo-stat-item is-oranges tabular" title="${isRu ? "Апельсины" : "Oranges"}">
            <img src="./assets/pet/items/orange_currency.png" alt="" width="18" height="18" />
            <span>${u.oranges_balance || 0}</span>
          </span>
          <span class="duo-stat-item is-words tabular" title="${isRu ? "Освоено слов" : "Words mastered"}">
            ${phIcon("bookOpen")}<span>${summary.mastered_words || 0}</span>
          </span>
          ${
            dueTotal > 0
              ? `<span class="duo-stat-item is-due tabular" title="${isRu ? "На повторении" : "Due for review"}">
                   ${phIcon("arrowsClockwise")}<span>${dueTotal}</span>
                 </span>`
              : ""
          }
        </div>
      </header>

      <div class="duo-units-stack">
        ${sectionsHtml}
      </div>

      <!-- Guidebook Modal Host -->
      <div class="lp-sheet-backdrop hidden" id="duo-guide-backdrop">
        <div class="lp-sheet" id="duo-guide-sheet" role="dialog" aria-modal="true"></div>
      </div>
    </div>
  `;

  container.querySelectorAll("[data-topic-img]").forEach((img) => {
    attachSafeImgFallback(img, "topic", img.dataset.topicImg || "globe");
  });
  container.querySelectorAll("[data-safe-mascot]").forEach((img) => {
    attachSafeImgFallback(img, "mascot");
  });

  function renderActivePopover() {
    container.querySelectorAll("[data-popover-slot]").forEach((slot) => {
      slot.innerHTML = "";
    });
    if (!openKey) return;
    const slot = container.querySelector(`[data-popover-slot="${CSS.escape(openKey)}"]`);
    const info = lessonIndex.get(openKey);
    if (!slot || !info) return;

    const { sec, tp, les, idxInTopic, totalInTopic, offset = 0 } = info;
    const isLocked = les.state === "locked";
    const isDone = les.state === "completed";
    const isReview = les.state === "needs_review";

    if (isLocked) {
      slot.innerHTML = `
        <div class="duo-popover is-locked" style="--nx:${offset}px">
          <div class="duo-pop-title">${escapeHtml(les.title)}</div>
          <div class="duo-pop-sub">${escapeHtml(les.lock_reason || tp.lock_reason || (isRu ? "Заверши предыдущий урок, чтобы открыть этот шаг." : "Complete the previous lesson first."))}</div>
          <button type="button" class="duo-pop-btn is-muted" disabled>
            ${phIcon("lockSimpleFill")}<span>${isRu ? "ЗАБЛОКИРОВАНО" : "LOCKED"}</span>
          </button>
        </div>
      `;
      return;
    }

    const orangeIconHtml = `<img src="./assets/pet/items/orange_currency.png" alt="" class="duo-inline-orange" />`;
    const ctaHtml = les.can_resume
      ? isRu
        ? `<span>ПРОДОЛЖИТЬ · ШАГ ${les.resume_step + 1}/${les.total_steps}</span>`
        : `<span>RESUME · STEP ${les.resume_step + 1}/${les.total_steps}</span>`
      : isReview
        ? isRu
          ? `<span>ПОВТОРИТЬ: +${les.oranges_reward}</span>${orangeIconHtml}`
          : `<span>REVIEW: +${les.oranges_reward}</span>${orangeIconHtml}`
        : isDone
          ? isRu
            ? `<span>ПОВТОРИТЬ УРОК (${les.best_accuracy || 100}%)</span>`
            : `<span>PRACTICE AGAIN (${les.best_accuracy || 100}%)</span>`
          : isRu
            ? `<span>НАЧАТЬ: +${les.oranges_reward}</span>${orangeIconHtml}`
            : `<span>START: +${les.oranges_reward}</span>${orangeIconHtml}`;

    const cleanLessonTitle = les.title.replace(/^Урок\s+\d+\.\s*/i, "").replace(/^Lesson\s+\d+\.\s*/i, "");
    const metaSub = `${tp.title} · ${isRu ? `Урок ${idxInTopic} из ${totalInTopic}` : `Lesson ${idxInTopic} of ${totalInTopic}`}`;

    slot.innerHTML = `
      <div class="duo-popover ${isDone ? "is-done" : isReview ? "is-review" : "is-active"}" style="--sec-accent:${sec.accent};--nx:${offset}px">
        <div class="duo-pop-title">${escapeHtml(cleanLessonTitle)}</div>
        <div class="duo-pop-sub">${escapeHtml(metaSub)}</div>
        <button type="button" class="duo-pop-btn" data-pop-start="1">
          ${ctaHtml}
        </button>
      </div>
    `;

    slot.querySelector("[data-pop-start]")?.addEventListener("click", () => {
      haptic("medium");
      onStartLesson?.(tp.id, les.id, isDone);
    });
  }

  renderActivePopover();

  // Puck clicks toggle that lesson's anchored popover
  container.querySelectorAll("[data-puck-key]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.puckKey;
      const info = lessonIndex.get(k);
      haptic(info?.les?.state === "locked" ? "warning" : "selection");
      openKey = openKey === k ? null : k;
      renderActivePopover();
      const slot = openKey ? container.querySelector(`[data-popover-slot="${CSS.escape(openKey)}"]`) : null;
      slot?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  });

  // Jump Here / Section Skill Confirmation Test
  container.querySelectorAll("[data-jump-section]").forEach((btn) => {
    btn.addEventListener("click", () => {
      haptic("medium");
      onStartPlacement?.(btn.dataset.jumpSection);
    });
  });

  // Unit Guidebook Sheet (Words + Grammar Rules of the section)
  const guideBackdrop = container.querySelector("#duo-guide-backdrop");
  const guideSheet = container.querySelector("#duo-guide-sheet");

  function closeGuide() {
    guideBackdrop?.classList.add("hidden");
  }
  guideBackdrop?.addEventListener("click", (e) => {
    if (e.target === guideBackdrop) closeGuide();
  });

  container.querySelectorAll("[data-open-guide]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const gb = guidebookIndex.get(btn.dataset.openGuide);
      if (!gb || !guideSheet || !guideBackdrop) return;
      haptic("light");

      const rulesHtml = (gb.rules || [])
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
                <button type="button" class="gb-phrase-btn" data-gb-tts="${escapeHtml(c.tts)}" data-gb-card>
                  <span class="gb-phrase-copy">
                    <span class="gb-phrase-en">${escapeHtml(c.left)}</span>
                    <span class="gb-phrase-ru">${escapeHtml(c.right)}${c.sub ? ` · ${escapeHtml(c.sub)}` : ""}</span>
                  </span>
                  <span class="gb-phrase-ic">${phIcon("speakerHigh")}</span>
                </button>`
                )
                .join("")}
            </div>
            ${
              r.contrast_tip
                ? `<div class="lt-tip-box" style="margin-top:10px">
                     <div class="lt-tip-icon">${phIcon("lightbulb")}</div>
                     <div class="lt-tip-text">${escapeHtml(r.contrast_tip)}</div>
                   </div>`
                : ""
            }
          </div>`;
        })
        .join("");

      const wordsHtml = (gb.words || [])
        .map(
          (w) => `
          <div class="gb-word-row">
            <div>
              <div class="gb-w-en">${escapeHtml(w.word)} <span class="gb-w-ipa">${escapeHtml(w.ipa || "")}</span></div>
              <div class="gb-w-ru">${escapeHtml(w.translation)}</div>
              <div class="gb-w-ex">${escapeHtml(w.example)}</div>
            </div>
            <button type="button" class="lt-tts-btn is-sm" data-gb-tts="${escapeHtml(w.word)}" aria-label="Listen">
              ${phIcon("speakerHigh")}
            </button>
          </div>`
        )
        .join("");

      guideSheet.innerHTML = `
        <div class="lp-sheet-handle"></div>
        <div class="lp-sheet-head">
          <div style="flex:1;min-width:0">
            <h3 class="lp-sheet-title">${escapeHtml(gb.title)}</h3>
            <div class="lp-sheet-meta">${isRu ? "Справочник раздела" : "Unit Guidebook"} · ${escapeHtml(gb.cefr)}</div>
          </div>
          <button type="button" class="lp-sheet-x" data-close-guide aria-label="Close">${phIcon("xBold")}</button>
        </div>
        <div class="gb-section-lbl">${isRu ? "Ключевые правила" : "Grammar Tips"}</div>
        ${rulesHtml}
        <div class="gb-section-lbl" style="margin-top:16px">${isRu ? "Ключевые слова и фразы" : "Key Vocabulary"}</div>
        <div class="gb-words-list">${wordsHtml}</div>
      `;

      guideSheet.querySelector("[data-close-guide]")?.addEventListener("click", closeGuide);
      guideSheet.querySelectorAll("[data-gb-tts]").forEach((tb) => {
        tb.addEventListener("click", () => {
          if (tb.hasAttribute("data-gb-card")) {
            const parent = tb.closest(".gb-phrase-grid");
            parent?.querySelectorAll("[data-gb-card]").forEach((c) => c.classList.toggle("is-active", c === tb));
            haptic("selection");
          }
          if (u.tts_enabled !== false) {
            speakText(tb.dataset.gbTts, targetLang, tb);
          }
        });
      });

      guideBackdrop.classList.remove("hidden");
    });
  });

  // Scroll active lesson smoothly into view on initial open
  requestAnimationFrame(() => {
    const curEl = container.querySelector(".duo-puck.is-current");
    if (curEl) {
      curEl.scrollIntoView({ behavior: "instant", block: "center" });
    }
  });

  return () => {
    closeGuide();
  };
}

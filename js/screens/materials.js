import { api, haptic } from "../api.js?v=1796548398";
import { attachSafeImgFallback, phIcon, topicIllustrationUrl } from "../icons.js?v=1796548398";
import { escapeHtml } from "../vfx.js?v=1796548398";

/**
 * Scrollify Sequential Learning Path ("Материалы"):
 * - Duolingo-inspired vertical winding course path organized into progressive Sections (A1 -> B2)
 * - Strict visual node states: completed (colored + check), current (highlighted + start pill),
 *   available (ready), locked (muted + padlock + requirement sheet)
 * - Tapping an unlocked topic reveals its sequential Lesson List (Vocab -> Grammar -> Practice ->
 *   Dialogue -> Knowledge Checkpoint -> Adaptive Review)
 * - Launches the dedicated 5-stage Interactive Lesson Player
 */

const PATH_OFFSETS = [0, -56, -72, -32, 36, 70, 48, 0];

function lessonKindBadge(kind, isRu) {
  const map = {
    vocab: isRu ? "Слова" : "Words",
    grammar: isRu ? "Грамматика" : "Grammar",
    practice: isRu ? "Практика" : "Practice",
    dialogue: isRu ? "Диалог" : "Dialogue",
    checkpoint: isRu ? "Проверка" : "Checkpoint",
    adaptive_review: isRu ? "Повторение" : "Smart Review",
  };
  return map[kind] || (isRu ? "Урок" : "Lesson");
}

function lessonKindIcon(kind) {
  if (kind === "vocab") return "bookOpen";
  if (kind === "grammar") return "lightbulb";
  if (kind === "checkpoint") return "sealCheckFill";
  if (kind === "adaptive_review") return "arrowsClockwise";
  if (kind === "dialogue") return "chatCircle";
  return "sparkle";
}

export async function renderMaterialsScreen({
  container,
  state,
  t,
  signal = undefined,
  isStale = null,
  onStartLesson,
}) {
  const pathData = await api.getLearnPath({ signal });
  if (isStale?.()) return () => {};

  const isRu = state.bootstrap.user.ui_language === "ru";
  const sections = pathData.sections || [];
  const focus = pathData.current_focus;
  const summary = pathData.adaptive_summary || {};

  // Flatten index for fast lookup
  const topicById = new Map();
  const sectionById = new Map();
  sections.forEach((sec) => {
    sectionById.set(sec.id, sec);
    (sec.topics || []).forEach((tp) => topicById.set(tp.id, { topic: tp, section: sec }));
  });

  const dueTotal = Number(summary.due_words_count || 0) + Number(summary.due_rules_count || 0);
  const overallPct = Math.round(
    (Number(summary.completed_lessons || 0) / Math.max(1, Number(summary.total_lessons || 1))) * 100
  );

  let globalNodeIdx = 0;

  const sectionsHtml = sections
    .map((sec) => {
      const topics = sec.topics || [];
      const nodesHtml = topics
        .map((tp, idxInSec) => {
          const offsetX = PATH_OFFSETS[globalNodeIdx % PATH_OFFSETS.length];
          globalNodeIdx += 1;
          const isCompleted = tp.state === "completed";
          const isCurrent = tp.state === "current";
          const isLocked = tp.state === "locked";
          const isAvailable = tp.state === "available";

          const ringR = 42;
          const ringCirc = +(2 * Math.PI * ringR).toFixed(1);
          const ringOffset = +(ringCirc * (1 - (tp.progress_pct || 0) / 100)).toFixed(1);

          let badgeHtml = "";
          if (isCompleted) {
            badgeHtml = `<span class="lp-node-badge is-done" aria-hidden="true">${phIcon("checkBold")}</span>`;
          } else if (isLocked) {
            badgeHtml = `<span class="lp-node-badge is-locked" aria-hidden="true">${phIcon("lockSimpleFill")}</span>`;
          } else if (tp.due_reviews > 0) {
            badgeHtml = `<span class="lp-node-badge is-review" aria-hidden="true">${phIcon("arrowsClockwise")}</span>`;
          }

          const calloutLabel = isCurrent
            ? tp.next_lesson?.can_resume
              ? isRu
                ? "ПРОДОЛЖИТЬ"
                : "RESUME"
              : isRu
                ? "НАЧАТЬ"
                : "START"
            : "";

          // Connector line to next topic in same section
          let connectorHtml = "";
          if (idxInSec < topics.length - 1) {
            const nextOffset = PATH_OFFSETS[globalNodeIdx % PATH_OFFSETS.length];
            const x1 = 100 + offsetX;
            const x2 = 100 + nextOffset;
            const cx = (x1 + x2) / 2 + (x2 >= x1 ? 14 : -14);
            const connDone = isCompleted ? "is-done" : isLocked ? "is-locked" : "is-active";
            connectorHtml = `
              <svg class="lp-connector ${connDone}" viewBox="0 0 200 44" preserveAspectRatio="none" aria-hidden="true">
                <path d="M ${x1} 0 Q ${cx} 22 ${x2} 44" fill="none" stroke-width="5" stroke-linecap="round" />
              </svg>
            `;
          }

          return `
            <div class="lp-node-row">
              <div class="lp-node-anchor" style="--lp-offset:${offsetX}px;--sec-accent:${sec.accent}">
                ${calloutLabel ? `<div class="lp-start-callout">${calloutLabel}</div>` : ""}
                <button
                  type="button"
                  class="lp-node-btn is-${tp.state}"
                  data-lp-topic="${escapeHtml(tp.id)}"
                  aria-label="${escapeHtml(tp.title)}"
                >
                  <svg class="lp-node-ring" viewBox="0 0 94 94" aria-hidden="true">
                    <circle class="lp-ring-bg" cx="47" cy="47" r="${ringR}" />
                    <circle
                      class="lp-ring-fg"
                      cx="47"
                      cy="47"
                      r="${ringR}"
                      stroke-dasharray="${ringCirc}"
                      stroke-dashoffset="${isLocked ? ringCirc : ringOffset}"
                    />
                  </svg>
                  <span class="lp-node-disc">
                    <img
                      class="lp-node-icon"
                      src="${topicIllustrationUrl(tp.icon_key)}"
                      alt=""
                      data-topic-img="${escapeHtml(tp.icon_key)}"
                    />
                  </span>
                  ${badgeHtml}
                </button>
                <div class="lp-node-caption">
                  <div class="lp-node-title">${escapeHtml(tp.title)}</div>
                  <div class="lp-node-meta tabular">
                    ${
                      isLocked
                        ? isRu
                          ? "Заблокировано"
                          : "Locked"
                        : `${tp.completed_lessons}/${tp.total_lessons} ${isRu ? "ур." : "les."}`
                    }
                  </div>
                </div>
              </div>
              ${connectorHtml}
            </div>
          `;
        })
        .join("");

      return `
        <section class="lp-section is-${sec.state}" style="--sec-accent:${sec.accent}">
          <div class="lp-section-banner">
            <div class="lp-section-banner-top">
              <span class="lp-section-cefr">${escapeHtml(sec.cefr)}</span>
              <span class="lp-section-progress tabular">${sec.completed_topics}/${sec.total_topics} ${isRu ? "тем" : "topics"}</span>
            </div>
            <h2 class="lp-section-title">${escapeHtml(sec.title)}</h2>
            <p class="lp-section-sub">${escapeHtml(sec.subtitle)}</p>
          </div>
          <div class="lp-path-column">
            ${nodesHtml}
          </div>
        </section>
      `;
    })
    .join("");

  container.innerHTML = `
    <div class="scroll-screen lp-screen screen-enter">
      <div class="lp-header">
        <div>
          <div class="lp-eyebrow">${escapeHtml(pathData.course_title || "Scrollify")}</div>
          <h1 class="lp-main-title">${isRu ? "Путь обучения" : "Learning Path"}</h1>
        </div>
        <div class="lp-overall-pill tabular">${overallPct}%</div>
      </div>

      ${
        focus
          ? `
        <div class="lp-focus-card">
          <div class="lp-focus-top">
            <span class="lp-focus-badge">${isRu ? "Сейчас изучаешь" : "Up next"}</span>
            <span class="lp-focus-sec">${escapeHtml(focus.section_title)}</span>
          </div>
          <div class="lp-focus-topic">${escapeHtml(focus.topic_title)}</div>
          <div class="lp-focus-lesson">${escapeHtml(focus.lesson_title)}</div>
          <div class="lp-focus-stats">
            <span class="lp-stat-chip tabular">${phIcon("bookOpen")}<span>${summary.mastered_words || 0} ${isRu ? "слов освоено" : "words mastered"}</span></span>
            <span class="lp-stat-chip tabular">${phIcon("sealCheckFill")}<span>${summary.completed_lessons || 0}/${summary.total_lessons || 0} ${isRu ? "уроков" : "lessons"}</span></span>
            ${
              dueTotal > 0
                ? `<span class="lp-stat-chip is-warn tabular">${phIcon("arrowsClockwise")}<span>${dueTotal} ${isRu ? "на повторении" : "to review"}</span></span>`
                : ""
            }
          </div>
          <button
            type="button"
            class="lp-3d-btn lp-3d-btn-primary"
            data-lp-quick-start="${escapeHtml(focus.topic_id)}"
            data-lp-quick-lesson="${escapeHtml(focus.lesson_id)}"
          >
            ${
              focus.can_resume
                ? isRu
                  ? `Продолжить урок (шаг ${focus.resume_step + 1}/${focus.total_steps})`
                  : `Resume lesson (step ${focus.resume_step + 1}/${focus.total_steps})`
                : isRu
                  ? "Начать урок"
                  : "Start Lesson"
            }
          </button>
        </div>
      `
          : ""
      }

      <div class="lp-sections-stack">
        ${sectionsHtml}
      </div>

      <div class="lp-sheet-backdrop hidden" id="lp-sheet-backdrop">
        <div class="lp-sheet" id="lp-sheet" role="dialog" aria-modal="true"></div>
      </div>
    </div>
  `;

  container.querySelectorAll("[data-topic-img]").forEach((img) => {
    attachSafeImgFallback(img, "topic", img.dataset.topicImg || "globe");
  });

  const backdrop = container.querySelector("#lp-sheet-backdrop");
  const sheet = container.querySelector("#lp-sheet");

  function closeSheet() {
    if (!backdrop) return;
    backdrop.classList.add("hidden");
  }

  backdrop?.addEventListener("click", (e) => {
    if (e.target === backdrop) closeSheet();
  });

  function openTopicSheet(topicId) {
    const entry = topicById.get(topicId);
    if (!entry || !sheet || !backdrop) return;
    const { topic: tp, section: sec } = entry;

    if (tp.state === "locked") {
      haptic("warning");
      sheet.innerHTML = `
        <div class="lp-sheet-handle"></div>
        <div class="lp-locked-box">
          <div class="lp-locked-icon">${phIcon("lockSimpleFill")}</div>
          <h3 class="lp-sheet-title">${escapeHtml(tp.title)}</h3>
          <p class="lp-sheet-desc">${escapeHtml(tp.description)}</p>
          <div class="lp-lock-reason">${escapeHtml(tp.lock_reason || "")}</div>
          ${
            focus
              ? `<button type="button" class="lp-3d-btn lp-3d-btn-primary" data-sheet-goto-focus>
                   ${isRu ? `Перейти к «${escapeHtml(focus.topic_title)}»` : `Go to «${escapeHtml(focus.topic_title)}»`}
                 </button>`
              : ""
          }
          <button type="button" class="lp-sheet-close-btn" data-sheet-close>
            ${isRu ? "Понятно" : "Got it"}
          </button>
        </div>
      `;
      sheet.querySelector("[data-sheet-close]")?.addEventListener("click", closeSheet);
      sheet.querySelector("[data-sheet-goto-focus]")?.addEventListener("click", () => {
        closeSheet();
        if (focus) onStartLesson?.(focus.topic_id, focus.lesson_id);
      });
      backdrop.classList.remove("hidden");
      return;
    }

    haptic("light");
    const lessonsHtml = (tp.lessons || [])
      .map((les) => {
        const lLocked = les.state === "locked";
        const lDone = les.state === "completed";
        const lCurrent = les.state === "current";
        const statusTag = lDone
          ? `<span class="lp-les-status is-done">${phIcon("checkBold")} ${les.best_accuracy || 100}%</span>`
          : lLocked
            ? `<span class="lp-les-status is-locked">${phIcon("lockSimpleFill")}</span>`
            : les.can_resume
              ? `<span class="lp-les-status is-current">${isRu ? `Шаг ${les.resume_step + 1}/${les.total_steps}` : `Step ${les.resume_step + 1}/${les.total_steps}`}</span>`
              : `<span class="lp-les-status is-open">+${les.oranges_reward} 🍊</span>`;

        return `
          <button
            type="button"
            class="lp-lesson-row is-${les.state}"
            data-sheet-lesson="${escapeHtml(les.id)}"
            data-sheet-locked="${lLocked ? "1" : "0"}"
            data-sheet-lock-msg="${escapeHtml(les.lock_reason || "")}"
          >
            <div class="lp-lesson-icon-box" style="--sec-accent:${sec.accent}">
              ${phIcon(lDone ? "checkBold" : lLocked ? "lockSimpleFill" : lessonKindIcon(les.kind))}
            </div>
            <div class="lp-lesson-body">
              <div class="lp-lesson-kicker">
                <span>${lessonKindBadge(les.kind, isRu)}</span>
                <span>· ${les.estimated_min || 3} ${isRu ? "мин" : "min"}</span>
              </div>
              <div class="lp-lesson-title">${escapeHtml(les.title)}</div>
              <div class="lp-lesson-sub">${escapeHtml(lLocked && les.lock_reason ? les.lock_reason : les.subtitle)}</div>
            </div>
            <div class="lp-lesson-right">${statusTag}</div>
          </button>
        `;
      })
      .join("");

    sheet.innerHTML = `
      <div class="lp-sheet-handle"></div>
      <div class="lp-sheet-head" style="--sec-accent:${sec.accent}">
        <div class="lp-sheet-head-icon">
          <img src="${topicIllustrationUrl(tp.icon_key)}" alt="" data-topic-img="${escapeHtml(tp.icon_key)}" />
        </div>
        <div style="flex:1;min-width:0">
          <div class="lp-sheet-kicker">${escapeHtml(sec.title)} · ${escapeHtml(sec.cefr)}</div>
          <h3 class="lp-sheet-title">${escapeHtml(tp.title)}</h3>
          <div class="lp-sheet-meta tabular">
            ${tp.words_count} ${isRu ? "слов" : "words"} · ${tp.grammar_count} ${isRu ? "правило" : "rule"} · ${tp.progress_pct}%
          </div>
        </div>
        <button type="button" class="lp-sheet-x" data-sheet-close aria-label="Close">✕</button>
      </div>
      <p class="lp-sheet-desc">${escapeHtml(tp.description)}</p>
      <div class="lp-lessons-list">
        ${lessonsHtml}
      </div>
    `;

    sheet.querySelectorAll("[data-topic-img]").forEach((img) => {
      attachSafeImgFallback(img, "topic", img.dataset.topicImg || "globe");
    });
    sheet.querySelector("[data-sheet-close]")?.addEventListener("click", closeSheet);

    sheet.querySelectorAll("[data-sheet-lesson]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.dataset.sheetLocked === "1") {
          haptic("warning");
          btn.classList.remove("is-shake");
          void btn.offsetWidth;
          btn.classList.add("is-shake");
          return;
        }
        haptic("medium");
        const lid = btn.dataset.sheetLesson;
        closeSheet();
        onStartLesson?.(tp.id, lid);
      });
    });

    backdrop.classList.remove("hidden");
  }

  container.querySelector("[data-lp-quick-start]")?.addEventListener("click", (e) => {
    const btn = e.currentTarget;
    haptic("medium");
    onStartLesson?.(btn.dataset.lpQuickStart, btn.dataset.lpQuickLesson);
  });

  container.querySelectorAll("[data-lp-topic]").forEach((btn) => {
    btn.addEventListener("click", () => openTopicSheet(btn.dataset.lpTopic));
  });

  // Scroll current topic smoothly into comfortable view on initial load
  requestAnimationFrame(() => {
    const curNode = container.querySelector(".lp-node-btn.is-current");
    if (curNode) {
      curNode.scrollIntoView({ behavior: "instant", block: "center" });
    }
  });

  return () => {
    closeSheet();
  };
}

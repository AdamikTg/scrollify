import { haptic } from "./api.js?v=1796548143";
import { playAnswerSfx } from "./audio.js?v=1796548143";
import { orangeArtHtml, phIcon } from "./icons.js?v=1796548143";

/**
 * Duolingo-Inspired Dynamic Celebration VFX Engine:
 * - Outlined spring-popping celebration typography ("ИДЕАЛЬНО!" / "PERFECT!" / "5 ПОДРЯД!")
 * - Radiating stylized SVG energy lightning bolts & flying diamond/square confetti particles
 * - Rising scalloped wave feedback drawer with Oranges reward + Capybara auto-fed pill
 * Respects `reduced-motion` cleanly.
 */
export function triggerAnswerVFX({
  isCorrect,
  tier = "perfect",
  streak = 0,
  reward = null,
  explanation = "",
  correctDisplay = "",
  t,
  onContinue,
}) {
  const layer = document.getElementById("vfx-layer");
  if (!layer) return;
  layer.innerHTML = "";

  const reduced = document.documentElement.classList.contains("reduced-motion");
  haptic(isCorrect ? "success" : "error");
  playAnswerSfx(isCorrect);

  // 1. Burst Celebration (ONLY on correct answers)
  if (isCorrect && !reduced) {
    const burst = document.createElement("div");
    burst.className = "vfx-burst-wrap";
    burst.setAttribute("aria-hidden", "true");

    const isStreak = tier === "streak" && streak >= 5;
    const badgeLabel = isStreak
      ? `${streak} ${t("celeb_streak")}`
      : tier === "perfect"
      ? t("celeb_perfect")
      : t("celeb_great");

    // Stylized SVG energy arcs (inspired directly by user's Duolingo screenshot!)
    const boltColor = isStreak ? "#7FA6DE" : "#FFD54F";
    burst.innerHTML = `
      <svg class="vfx-bolts-svg" viewBox="0 0 390 844" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M-20 220 L130 185 L155 110 L195 145 L165 215 L-20 258 Z" fill="${boltColor}" opacity="0.72"/>
        <path d="M410 310 L265 270 L290 365 L350 385 L410 510 Z" fill="${boltColor}" opacity="0.65"/>
        <path d="M85 470 L125 535 L195 510 L120 568 L65 492 Z" fill="${boltColor}" opacity="0.78"/>
        <path d="M-10 545 L62 630 L28 650 L-10 595 Z" fill="${boltColor}" opacity="0.6"/>
      </svg>
      ${isStreak ? `<div class="vfx-streak-sub">${streak} ${t("celeb_streak")}</div>` : ""}
      <div class="vfx-word-badge ${isStreak ? "is-streak" : ""}">${badgeLabel}</div>
    `;

    // Radiating confetti particles
    const palette = ["#F08A24", "#557DB5", "#34B369", "#FFD54F", "#87B4EB"];
    for (let i = 0; i < 16; i++) {
      const p = document.createElement("span");
      p.className = "vfx-particle";
      const angle = (Math.PI * 2 * i) / 16 + (Math.random() * 0.25 - 0.12);
      const dist = 85 + Math.random() * 115;
      p.style.setProperty("--dx", `${Math.round(Math.cos(angle) * dist)}px`);
      p.style.setProperty("--dy", `${Math.round(Math.sin(angle) * dist)}px`);
      p.style.setProperty("--rot", `${Math.round((Math.random() - 0.5) * 320)}deg`);
      p.style.background = palette[i % palette.length];
      p.style.width = `${7 + (i % 3) * 3}px`;
      p.style.height = `${7 + (i % 3) * 3}px`;
      burst.appendChild(p);
    }

    layer.appendChild(burst);
    setTimeout(() => burst.remove(), 1050);
  }

  // 2. Rising Duolingo-Inspired Feedback Drawer with High Contrast & Crisp Phosphor/Original Icons
  const sheet = document.createElement("div");
  sheet.className = "vfx-wave-sheet";
  const waveFill = isCorrect ? "var(--success-wave)" : "var(--error-wave)";

  const rewardChips = [];
  if (isCorrect && reward?.oranges_awarded > 0) {
    rewardChips.push(
      `<span class="vfx-chip is-orange tabular">+${reward.oranges_awarded} ${orangeArtHtml(17)}</span>`
    );
  }
  if (isCorrect && reward?.fed) {
    rewardChips.push(
      `<span class="vfx-chip is-fed">${phIcon("pawPrintFill")}<span>${escapeHtml(t("capy_fed_chip"))}</span></span>`
    );
  }

  sheet.innerHTML = `
    <svg class="vfx-wave-svg" viewBox="0 0 390 24" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M0 24 L0 14 Q48 2 98 12 Q155 0 212 11 Q268 -1 328 11 Q364 5 390 14 L390 24 Z" fill="${waveFill}"/>
    </svg>
    <div class="vfx-wave-body ${isCorrect ? "" : "is-error"}">
      <div class="vfx-wave-head">
        <div class="vfx-wave-title">
          <span class="vfx-status-badge">${phIcon(isCorrect ? "checkBold" : "xBold")}</span>
          <span>${escapeHtml(isCorrect ? t("correct_title") : t("wrong_title"))}</span>
        </div>
        ${rewardChips.length ? `<div class="vfx-reward-chips">${rewardChips.join("")}</div>` : ""}
      </div>
      ${
        !isCorrect
          ? `<div class="vfx-wave-explain">
              ${
                correctDisplay
                  ? `<div class="vfx-explain-answer-label">${escapeHtml(t("correct_answer_is"))}</div>
                     <div class="vfx-explain-answer-val">${escapeHtml(correctDisplay)}</div>`
                  : ""
              }
              ${explanation ? `<div class="vfx-explain-note">${escapeHtml(explanation)}</div>` : ""}
            </div>`
          : ""
      }
      <button type="button" class="vfx-cta-btn ${isCorrect ? "" : "is-error"}" data-vfx-continue>
        ${escapeHtml(t("btn_continue"))}
      </button>
    </div>
  `;

  sheet.querySelector("[data-vfx-continue]")?.addEventListener("click", () => {
    haptic("light");
    layer.innerHTML = "";
    onContinue?.();
  });

  layer.appendChild(sheet);
}

export function clearVFX() {
  const layer = document.getElementById("vfx-layer");
  if (layer) layer.innerHTML = "";
}

export function showToast({ title, subtitle = "", icon = null, duration = 3600 }) {
  const root = document.getElementById("toast-root");
  if (!root) return;
  const card = document.createElement("div");
  card.className = "toast-card";
  card.innerHTML = `
    ${icon ? `<img src="${icon}" alt="" class="toast-icon" />` : ""}
    <div>
      <div class="toast-title">${escapeHtml(title)}</div>
      ${subtitle ? `<div class="toast-sub">${escapeHtml(subtitle)}</div>` : ""}
    </div>
  `;
  root.appendChild(card);
  setTimeout(() => {
    card.style.opacity = "0";
    card.style.transform = "translateY(-10px)";
    card.style.transition = "all 240ms ease";
    setTimeout(() => card.remove(), 250);
  }, duration);
}

export function showSadErrorState({ container, title, message = "", retryLabel = "Повторить", onRetry = null }) {
  if (!container) return;
  container.innerHTML = `
    <div class="empty-state-box">
      <img src="./assets/mascot/capybara_sad_limit.png" alt="Capybara" class="sad-mascot-img" />
      <h2 class="flow-heading" style="font-size:20px;margin:2px 0">${escapeHtml(title)}</h2>
      ${message ? `<p class="flow-sub" style="max-width:300px;margin:0">${escapeHtml(message)}</p>` : ""}
      ${onRetry ? `<button type="button" class="btn btn-primary" style="margin-top:8px" data-sad-retry>${escapeHtml(retryLabel)}</button>` : ""}
    </div>`;
  if (onRetry) {
    container.querySelector("[data-sad-retry]")?.addEventListener("click", onRetry);
  }
}

export function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

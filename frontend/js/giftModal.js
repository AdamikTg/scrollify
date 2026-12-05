import { api, haptic } from "./api.js";
import { attachSafeImgFallback } from "./icons.js";
import { escapeHtml, triggerAnswerVFX } from "./vfx.js";

function formatRussianDays(days) {
  const n = Math.abs(Number(days) || 0);
  const mod100 = n % 100;
  const mod10 = n % 10;
  if (mod100 >= 11 && mod100 <= 14) return `${n} дней`;
  if (mod10 === 1) return `${n} день`;
  if (mod10 >= 2 && mod10 <= 4) return `${n} дня`;
  return `${n} дней`;
}

/**
 * Opal-inspired full-screen gift unboxing experience when a user receives
 * a gifted Scrollify Premium subscription.
 * Claiming calls POST /api/gifts/{id}/claim so it never appears again.
 */
export function runGiftRevealFlow({ gift, onClaimed }) {
  const root = document.getElementById("flow-root");
  if (!root || !gift) {
    onClaimed?.(null);
    return;
  }

  root.classList.remove("hidden", "is-closing");

  const senderLabel = gift.sender_username
    ? `@${gift.sender_username.replace(/^@/, "")}`
    : gift.sender_display_name || "Scrollify";
  const durationLabel = formatRussianDays(gift.days);

  root.innerHTML = `
    <div class="gift-reveal-screen">
      <!-- Opal-inspired calm luminous aura -->
      <div class="gift-opal-aura" aria-hidden="true"></div>
      <div class="gift-opal-ring is-r1" aria-hidden="true"></div>
      <div class="gift-opal-ring is-r2" aria-hidden="true"></div>

      <div class="gift-reveal-inner">
        <div class="gift-hero-stage" id="gift-hero-stage">
          <!-- Soft golden/cobalt radiance rising from open box -->
          <div class="gift-box-glow" aria-hidden="true"></div>

          <!-- Floating sparkles emitted when box opens -->
          <div class="gift-sparkles" aria-hidden="true">
            <span class="gift-sp is-1">✦</span>
            <span class="gift-sp is-2">★</span>
            <span class="gift-sp is-3">✦</span>
            <span class="gift-sp is-4">●</span>
            <span class="gift-sp is-5">★</span>
            <span class="gift-sp is-6">✦</span>
          </div>

          <!-- Custom Scrollify Capybara mascot lovingly presenting the box -->
          <img
            src="/assets/mascot/capybara_paywall.png"
            alt="Scrollify Capybara"
            class="gift-capy-img"
            data-safe-mascot
          />

          <!-- Animated Flat-Vector Gift Box right in front of Capybara's paws -->
          <div class="gift-box-wrap" aria-hidden="true">
            <svg viewBox="0 0 180 156" class="gift-box-svg" xmlns="http://www.w3.org/2000/svg">
              <!-- Box Shadow -->
              <ellipse cx="90" cy="144" rx="54" ry="8" fill="rgba(42, 65, 99, 0.16)" />

              <!-- Glowing Open Light Cone (visible when .is-opened) -->
              <polygon class="gift-light-cone" points="48,70 132,70 162,4 18,4" fill="url(#giftRayGrad)" />

              <!-- Box Body Base -->
              <g class="gift-box-base">
                <rect x="36" y="70" width="108" height="72" rx="14" fill="#557DB5" stroke="#36547F" stroke-width="4" />
                <!-- Vertical Yuzu Ribbon -->
                <rect x="79" y="70" width="22" height="72" fill="#FF9F43" />
                <!-- Highlight -->
                <line x1="48" y1="84" x2="48" y2="128" stroke="#DCE8F8" stroke-width="4" stroke-linecap="round" opacity="0.4" />
              </g>

              <!-- Animated Lifting Lid + Bow -->
              <g class="gift-box-lid">
                <!-- Bow Loops -->
                <path d="M90 50 C70 24, 48 34, 62 52 C70 60, 84 56, 90 50 Z" fill="#F5D376" stroke="#D17B22" stroke-width="3.5" stroke-linejoin="round" />
                <path d="M90 50 C110 24, 132 34, 118 52 C110 60, 96 56, 90 50 Z" fill="#F5D376" stroke="#D17B22" stroke-width="3.5" stroke-linejoin="round" />
                <!-- Lid Rect -->
                <rect x="28" y="48" width="124" height="26" rx="10" fill="#6F94C8" stroke="#36547F" stroke-width="4" />
                <rect x="78" y="48" width="24" height="26" fill="#FF9F43" />
                <!-- Center Bow Knot -->
                <circle cx="90" cy="49" r="9.5" fill="#FF9F43" stroke="#D17B22" stroke-width="3.5" />
              </g>

              <defs>
                <linearGradient id="giftRayGrad" x1="90" y1="70" x2="90" y2="4" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="#F5D376" stop-opacity="0.72" />
                  <stop offset="100%" stop-color="#F5D376" stop-opacity="0" />
                </linearGradient>
              </defs>
            </svg>
          </div>
        </div>

        <div class="gift-copy-block" id="gift-copy-block">
          <div class="gift-premium-pill">⭐ Scrollify Premium</div>
          <h1 class="gift-title">Вам подарили Scrollify Premium!</h1>
          <p class="gift-sender">Подарок от <strong>${escapeHtml(senderLabel)}</strong></p>
          <div class="gift-duration-chip">Срок подписки: <strong>${escapeHtml(durationLabel)}</strong></div>
          ${gift.note ? `<p class="gift-note">«${escapeHtml(gift.note)}»</p>` : ""}
        </div>

        <div class="gift-cta-wrap" id="gift-cta-wrap">
          <button type="button" class="btn btn-primary btn-full gift-claim-btn" id="gift-claim-btn">
            Получить подарок
          </button>
        </div>
      </div>
    </div>
  `;

  root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

  const stage = root.querySelector("#gift-hero-stage");
  const copyBlock = root.querySelector("#gift-copy-block");
  const ctaWrap = root.querySelector("#gift-cta-wrap");
  const claimBtn = root.querySelector("#gift-claim-btn");

  // Choreographed Opal entrance: box settles -> gentle shake -> lid opens smoothly -> text + CTA reveal
  setTimeout(() => {
    stage?.classList.add("is-opening");
    haptic("light");
  }, 560);

  setTimeout(() => {
    stage?.classList.add("is-opened");
    copyBlock?.classList.add("is-visible");
    haptic("success");
  }, 820);

  setTimeout(() => {
    ctaWrap?.classList.add("is-visible");
  }, 1080);

  claimBtn?.addEventListener("click", async () => {
    if (claimBtn.disabled) return;
    claimBtn.disabled = true;
    haptic("success");

    try {
      const res = await api.claimGift(gift.id);
      triggerAnswerVFX({
        isCorrect: true,
        tier: "perfect",
        streak: 0,
        t: (k) => (k === "celeb_perfect" ? "Scrollify Premium!" : ""),
      });
      // Dismiss celebration drawer immediately and keep only confetti burst
      document.querySelector(".vfx-wave-sheet")?.remove();

      root.classList.add("is-closing");
      setTimeout(() => {
        root.classList.add("hidden");
        root.classList.remove("is-closing");
        root.innerHTML = "";
        onClaimed?.(res?.limits || null);
      }, 280);
    } catch {
      claimBtn.disabled = false;
    }
  });
}

import { api, haptic } from "../api.js";
import { playSfx } from "../audio.js";
import { attachSafeImgFallback, topicIllustrationUrl } from "../icons.js";
import { escapeHtml } from "../vfx.js";

const BADGE_SVGS = {
  completed: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="3.5 8.5 6.5 11.5 12.5 4.5"/></svg>`,
  not_started: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="7" width="9" height="6.5" rx="1.8"/><path d="M5.5 7V5.2a2.5 2.5 0 0 1 5 0V7"/></svg>`,
  needs_review: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 4.5v3.2H9.8"/><path d="M12.5 7.7A4.8 4.8 0 1 0 11.4 11.8"/></svg>`,
};

/**
 * Duolingo Pseudo-3D Educational Path × Scrollify Radial Constellation
 * - Preserves existing 3-tier hierarchy (Tier 0 central hub -> Tier 1 primary hubs -> Tier 2 subtopics)
 * - Extruded bottom-lip pseudo-3D circular buttons with physical press depression on tap
 * - Distinct states: in_progress (pulsing halo), available (raised luminous), completed (checkmark badge),
 *   needs_review (amber review ring), not_started (matte locked tile + lock badge)
 * - Organic curved SVG paths highlighting completed/in-progress branches
 */
export async function renderMaterialsScreen({ container, state, t, onOpenTopic }) {
  const data = await api.getMap();
  const nodes = data.nodes || [];
  const isRu = state.bootstrap.user.ui_language === "ru";

  const CENTER = 550;
  const MAX_R = 408;

  // Compute radial (x, y) coordinates from topics.json angle_deg & radius_factor
  const coords = new Map();
  nodes.forEach((n) => {
    if (n.tier === 0) {
      coords.set(n.id, { x: CENTER, y: CENTER });
    } else {
      const rad = ((Number(n.angle_deg || 0) - 90) * Math.PI) / 180;
      const dist = Number(n.radius_factor || (n.tier === 1 ? 0.48 : 0.89)) * MAX_R;
      coords.set(n.id, {
        x: Math.round(CENTER + Math.cos(rad) * dist),
        y: Math.round(CENTER + Math.sin(rad) * dist),
      });
    }
  });

  // Detect newly unlocked topics since user's last visit to Materials
  const seenKey = `scrollify_unlocked_topics_${data.direction || "ru_en"}`;
  let prevUnlocked = null;
  try {
    const raw = localStorage.getItem(seenKey);
    if (raw) prevUnlocked = new Set(JSON.parse(raw));
  } catch {
    prevUnlocked = null;
  }
  const unlockedNow = nodes.filter((n) => n.tier > 0 && n.state !== "not_started").map((n) => n.id);
  const newlyUnlocked = prevUnlocked
    ? new Set(unlockedNow.filter((id) => !prevUnlocked.has(id)))
    : new Set();
  try {
    localStorage.setItem(seenKey, JSON.stringify(unlockedNow));
  } catch {
    // ignore storage quota errors
  }

  // Overall progress across Tier 1/2 nodes for Tier 0 hub bezel indicator
  const hubNode = nodes.find((n) => n.tier === 0);
  const overallPct = hubNode ? Math.max(0, Math.min(100, Number(hubNode.progress_pct || 0))) : 0;

  // Build organic curved SVG route paths matching parent_id hierarchy
  const pathsSvg = nodes
    .filter((n) => n.parent_id && coords.has(n.parent_id))
    .map((n, idx) => {
      const a = coords.get(n.parent_id);
      const b = coords.get(n.id);
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const len = Math.hypot(dx, dy) || 1;
      const nx = -dy / len;
      const ny = dx / len;
      const bend = (idx % 2 === 0 ? 1 : -1) * Math.min(26, len * 0.11);
      const cx = Math.round((a.x + b.x) / 2 + nx * bend);
      const cy = Math.round((a.y + b.y) / 2 + ny * bend);
      const d = `M ${a.x} ${a.y} Q ${cx} ${cy} ${b.x} ${b.y}`;

      const isCompleted = n.state === "completed";
      const isActive = n.state === "in_progress";
      const isAvailable = n.state === "available";
      const isReview = n.state === "needs_review";

      const fgStroke = isCompleted
        ? "#2EA043"
        : isActive
        ? "#557DB5"
        : isReview
        ? "#F08A24"
        : isAvailable
        ? "#8FB0DB"
        : "var(--border-strong)";

      const dashAttr = n.state === "not_started" ? 'stroke-dasharray="7 7"' : "";
      const fgWidth = isCompleted || isActive ? 4.2 : isAvailable || isReview ? 3.2 : 2.2;
      const fgOpacity = isCompleted || isActive ? 0.92 : isAvailable || isReview ? 0.78 : 0.45;

      return `
        <path d="${d}" fill="none" stroke="var(--map-track-under)" stroke-width="8" stroke-linecap="round" opacity="0.55" />
        <path d="${d}" fill="none" stroke="${fgStroke}" stroke-width="${fgWidth}" stroke-linecap="round" opacity="${fgOpacity}" ${dashAttr} />
      `;
    })
    .join("");

  container.innerHTML = `
    <div class="map-screen">
      <div class="map-header">
        <div class="map-title-chip">${t("map_title")}</div>
        <div class="map-controls">
          <button type="button" class="map-ctrl-btn" data-zoom="in" aria-label="Zoom in">+</button>
          <button type="button" class="map-ctrl-btn" data-zoom="out" aria-label="Zoom out">−</button>
          <button type="button" class="map-ctrl-btn" data-zoom="reset" aria-label="Center">◎</button>
        </div>
      </div>

      <div class="map-legend">
        <span class="legend-pill"><span class="legend-dot" style="background:var(--brand-primary)"></span>${t("st_in_progress")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:#8FB0DB"></span>${t("st_available")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--success)"></span>${t("st_completed")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--warning)"></span>${t("st_needs_review")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--border-strong)"></span>${t("st_not_started")}</span>
      </div>

      <div class="map-canvas-wrap" id="map-canvas-wrap">
        <div class="map-world" id="map-world">
          <svg class="map-lines-svg" viewBox="0 0 1100 1100">${pathsSvg}</svg>
          ${nodes
            .map((n) => {
              const p = coords.get(n.id) || { x: CENTER, y: CENTER };
              const label = isRu ? n.title_ru : n.title_en;
              const isNewUnlock = newlyUnlocked.has(n.id);
              let innerVisual = "";

              if (n.tier === 0) {
                innerVisual =
                  data.direction === "ru_en"
                    ? `<svg viewBox="0 0 64 64" class="map-flag-svg" aria-hidden="true">
                         <clipPath id="flag-us-clip"><circle cx="32" cy="32" r="32"/></clipPath>
                         <g clip-path="url(#flag-us-clip)">
                           <rect width="64" height="64" fill="#FFFFFF"/>
                           <rect y="0" width="64" height="5" fill="#D94444"/>
                           <rect y="10" width="64" height="5" fill="#D94444"/>
                           <rect y="20" width="64" height="5" fill="#D94444"/>
                           <rect y="30" width="64" height="5" fill="#D94444"/>
                           <rect y="40" width="64" height="5" fill="#D94444"/>
                           <rect y="50" width="64" height="5" fill="#D94444"/>
                           <rect y="60" width="64" height="5" fill="#D94444"/>
                           <rect width="32" height="35" fill="#2F5185"/>
                           <circle cx="8" cy="8" r="1.9" fill="#FFFFFF"/><circle cx="16" cy="8" r="1.9" fill="#FFFFFF"/><circle cx="24" cy="8" r="1.9" fill="#FFFFFF"/>
                           <circle cx="12" cy="14" r="1.9" fill="#FFFFFF"/><circle cx="20" cy="14" r="1.9" fill="#FFFFFF"/>
                           <circle cx="8" cy="20" r="1.9" fill="#FFFFFF"/><circle cx="16" cy="20" r="1.9" fill="#FFFFFF"/><circle cx="24" cy="20" r="1.9" fill="#FFFFFF"/>
                           <circle cx="12" cy="26" r="1.9" fill="#FFFFFF"/><circle cx="20" cy="26" r="1.9" fill="#FFFFFF"/>
                         </g>
                       </svg>`
                    : `<svg viewBox="0 0 64 64" class="map-flag-svg" aria-hidden="true">
                         <clipPath id="flag-ru-clip"><circle cx="32" cy="32" r="32"/></clipPath>
                         <g clip-path="url(#flag-ru-clip)">
                           <rect y="0" width="64" height="21.5" fill="#FFFFFF"/>
                           <rect y="21.5" width="64" height="21.5" fill="#2B63B8"/>
                           <rect y="43" width="64" height="21.5" fill="#D94444"/>
                         </g>
                       </svg>`;
              } else {
                const imgSrc = topicIllustrationUrl(n.icon_key);
                innerVisual = `<img src="${imgSrc}" alt="" data-topic-img="${n.icon_key}" />`;
              }

              const badgeKind =
                n.tier === 0
                  ? null
                  : n.state === "completed"
                  ? "completed"
                  : n.state === "not_started"
                  ? "not_started"
                  : n.state === "needs_review"
                  ? "needs_review"
                  : null;

              const cornerBadgeHtml = badgeKind
                ? `<span class="map-node-badge is-${badgeKind}" aria-hidden="true">${BADGE_SVGS[badgeKind]}</span>`
                : n.tier === 0
                ? `<span class="map-hub-pct" aria-hidden="true">${overallPct}%</span>`
                : "";

              const pulseHtml =
                n.state === "in_progress"
                  ? `<span class="map-pulse-halo" aria-hidden="true"></span>`
                  : "";

              return `
                <button
                  type="button"
                  class="map-node tier-${n.tier} state-${n.state}${isNewUnlock ? " is-newly-unlocked" : ""}"
                  data-topic-id="${n.id}"
                  style="left:${p.x}px;top:${p.y}px"
                  aria-label="${escapeHtml(label)} (${t("st_" + n.state)})"
                >
                  <span class="map-node-3d">
                    ${pulseHtml}
                    <span class="map-lip" aria-hidden="true"></span>
                    <span class="map-cap">
                      <span class="map-cap-gloss" aria-hidden="true"></span>
                      ${innerVisual}
                    </span>
                    ${cornerBadgeHtml}
                  </span>
                  <span class="map-node-label">${escapeHtml(label)}</span>
                </button>`;
            })
            .join("")}
        </div>
      </div>
    </div>
  `;

  if (newlyUnlocked.size > 0) {
    playSfx("topic_unlock", { delayMs: 220, gain: 0.65 });
  }

  container.querySelectorAll("[data-topic-img]").forEach((img) => {
    attachSafeImgFallback(img, "topic", img.dataset.topicImg);
  });

  // ---- Interactive Pan & Zoom with Center-Fit ----
  const wrap = container.querySelector("#map-canvas-wrap");
  const world = container.querySelector("#map-world");

  let scale = 0.62;
  let tx = 0;
  let ty = 0;

  function centerMap() {
    const w = wrap.clientWidth || 390;
    const h = wrap.clientHeight || 720;
    scale = Math.min(0.66, Math.max(0.35, Math.min((w - 34) / 990, (h - 210) / 990)));
    tx = w / 2 - CENTER * scale;
    ty = h / 2 - CENTER * scale + 18;
    applyTransform(true);
  }

  function applyTransform(smooth = false) {
    world.style.transition = smooth ? "transform 280ms cubic-bezier(0.22, 1, 0.36, 1)" : "none";
    world.style.transform = `translate3d(${tx}px, ${ty}px, 0) scale(${scale})`;
  }

  centerMap();

  let panning = false;
  let moved = false;
  let px = 0;
  let py = 0;

  wrap.addEventListener("pointerdown", (e) => {
    panning = true;
    moved = false;
    px = e.clientX;
    py = e.clientY;
  });

  const onMove = (e) => {
    if (!panning) return;
    const dx = e.clientX - px;
    const dy = e.clientY - py;
    if (Math.abs(dx) > 4 || Math.abs(dy) > 4) moved = true;
    px = e.clientX;
    py = e.clientY;
    tx += dx;
    ty += dy;
    applyTransform(false);
  };

  const onUp = () => {
    panning = false;
  };

  window.addEventListener("pointermove", onMove);
  window.addEventListener("pointerup", onUp);

  wrap.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.12 : 0.9;
      zoomAt(factor);
    },
    { passive: false }
  );

  function zoomAt(factor) {
    const w = wrap.clientWidth || 390;
    const h = wrap.clientHeight || 720;
    const nextScale = Math.max(0.35, Math.min(1.45, scale * factor));
    const ratio = nextScale / scale;
    tx = w / 2 - (w / 2 - tx) * ratio;
    ty = h / 2 - (h / 2 - ty) * ratio;
    scale = nextScale;
    applyTransform(true);
  }

  container.querySelectorAll("[data-zoom]").forEach((btn) =>
    btn.addEventListener("click", () => {
      haptic("light");
      const mode = btn.dataset.zoom;
      if (mode === "in") zoomAt(1.22);
      else if (mode === "out") zoomAt(0.82);
      else centerMap();
    })
  );

  // Tactile press feedback + open topic feed or info sheet
  container.querySelectorAll("[data-topic-id]").forEach((nodeBtn) => {
    nodeBtn.addEventListener("click", () => {
      if (moved) return;
      haptic("selection");
      const node = nodes.find((n) => n.id === nodeBtn.dataset.topicId);
      if (!node) return;
      const title = isRu ? node.title_ru : node.title_en;
      if (node.tier === 0) {
        onOpenTopic(null, title);
        return;
      }
      onOpenTopic(node.id, title);
    });
  });

  return () => {
    window.removeEventListener("pointermove", onMove);
    window.removeEventListener("pointerup", onUp);
  };
}

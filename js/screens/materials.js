import { api, haptic } from "../api.js?v=1796546192";
import { attachSafeImgFallback, phIcon, topicIllustrationUrl } from "../icons.js?v=1796546192";
import { escapeHtml } from "../vfx.js?v=1796546192";

/**
 * Radial "Кружочки" Topic Tree — Duolingo Tactile Pseudo-3D Upgrade
 * - Preserves existing 3-tier radial hierarchy (Tier 0 central hub -> Tier 1 primary hubs -> Tier 2 subtopics)
 * - Duolingo-style extruded bottom-lip circular buttons that depress physically on tap
 * - Unified Phosphor SVG controls & state badges (completed checkmark, locked padlock, needs_review loop)
 * - Organic curved SVG route connectors highlighting completed & active branches
 */
export async function renderMaterialsScreen({ container, state, t, signal = undefined, isStale = null, onOpenTopic }) {
  const data = await api.getMap({ signal });
  if (isStale?.()) return () => {};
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

  const hubNode = nodes.find((n) => n.tier === 0);
  const overallPct = hubNode ? Math.max(0, Math.min(100, Number(hubNode.progress_pct || 0))) : 0;

  // Organic curved SVG route connectors with track base + semantic state highlight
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

      const isLocked = n.state === "locked" || n.state === "not_started";
      const dashAttr = isLocked ? 'stroke-dasharray="7 7"' : "";
      const fgWidth = isCompleted || isActive ? 4.2 : isAvailable || isReview ? 3.2 : 2.2;
      const fgOpacity = isCompleted || isActive ? 0.92 : isAvailable || isReview ? 0.8 : 0.42;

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
          <button type="button" class="map-ctrl-btn" data-zoom="in" aria-label="Zoom in">${phIcon("plus")}</button>
          <button type="button" class="map-ctrl-btn" data-zoom="out" aria-label="Zoom out">${phIcon("minus")}</button>
          <button type="button" class="map-ctrl-btn" data-zoom="reset" aria-label="Center">${phIcon("crosshair")}</button>
        </div>
      </div>

      <div class="map-legend">
        <span class="legend-pill"><span class="legend-dot" style="background:var(--brand-primary)"></span>${t("st_in_progress")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:#8FB0DB"></span>${t("st_available")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--success)"></span>${t("st_completed")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--warning)"></span>${t("st_needs_review")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--border-strong)"></span>${t("st_locked")}</span>
      </div>

      <div class="map-canvas-wrap" id="map-canvas-wrap">
        <div class="map-world" id="map-world">
          <svg class="map-lines-svg" viewBox="0 0 1100 1100">${pathsSvg}</svg>
          ${nodes
            .map((n) => {
              const p = coords.get(n.id) || { x: CENTER, y: CENTER };
              const label = isRu ? n.title_ru : n.title_en;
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

              const isLocked = n.state === "locked" || n.state === "not_started" || Boolean(n.is_locked);
              const badgeIconName =
                n.tier === 0
                  ? null
                  : n.state === "completed"
                  ? "checkBold"
                  : isLocked
                  ? "lockKeyFill"
                  : n.state === "needs_review"
                  ? "arrowsClockwise"
                  : null;

              const cornerBadgeHtml = badgeIconName
                ? `<span class="map-node-badge is-${isLocked ? "locked" : n.state}" aria-hidden="true">${phIcon(badgeIconName)}</span>`
                : n.tier === 0
                ? `<span class="map-hub-pct tabular" aria-hidden="true">${overallPct}%</span>`
                : n.state === "in_progress" && Number(n.progress_pct || 0) > 0
                ? `<span class="map-node-pct tabular" aria-hidden="true">${Math.round(Number(n.progress_pct))}%</span>`
                : "";

              return `
                <button
                  type="button"
                  class="map-node tier-${n.tier} state-${isLocked ? "locked" : n.state}"
                  data-topic-id="${n.id}"
                  data-locked="${isLocked ? "1" : "0"}"
                  style="left:${p.x}px;top:${p.y}px"
                  aria-label="${escapeHtml(label)} (${t("st_" + (isLocked ? "locked" : n.state))})"
                >
                  <span class="map-node-3d">
                    <span class="map-lip" aria-hidden="true"></span>
                    <span class="map-cap">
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

  function showLockedTopicSheet(node) {
    const modal = document.getElementById("modal-root");
    if (!modal) return;
    document.body.classList.add("has-sheet-open");
    const title = isRu ? node.title_ru : node.title_en;
    const reqText = isRu
      ? node.unlock_requirement_ru || "Сначала пройди предыдущую тему."
      : node.unlock_requirement_en || "Complete the prerequisite topic first.";
    const missing = node.missing_prerequisites || [];
    const firstUnlockedPrereq = missing
      .map((m) => nodes.find((n) => n.id === m.id))
      .find((n) => n && n.state !== "locked" && !n.is_locked);

    const closeSheet = () => {
      document.body.classList.remove("has-sheet-open");
      modal.classList.add("is-closing");
      setTimeout(() => {
        modal.classList.add("hidden");
        modal.classList.remove("is-closing");
        modal.innerHTML = "";
      }, 180);
    };

    modal.classList.remove("hidden", "is-closing");
    modal.innerHTML = `
      <div class="modal-backdrop" data-lock-close></div>
      <div class="modal-sheet locked-topic-sheet">
        <div class="modal-handle"></div>
        <div class="locked-sheet-head">
          <div class="locked-sheet-emblem">
            <img src="${topicIllustrationUrl(node.icon_key)}" alt="" />
            <span class="map-node-badge is-locked">${phIcon("lockKeyFill")}</span>
          </div>
          <div class="locked-sheet-kicker">${t("map_locked_title")}</div>
          <h3 class="locked-sheet-title">${escapeHtml(title)}</h3>
          <p class="locked-sheet-desc">${escapeHtml(reqText)}</p>
        </div>
        <div class="locked-sheet-actions">
          ${
            firstUnlockedPrereq
              ? `<button type="button" class="btn btn-primary btn-full" data-go-prereq="${firstUnlockedPrereq.id}">${t("map_locked_go_prereq")} «${escapeHtml(isRu ? firstUnlockedPrereq.title_ru : firstUnlockedPrereq.title_en)}»</button>`
              : ""
          }
          <button type="button" class="btn btn-secondary btn-full" data-lock-close>${t("map_locked_ok")}</button>
        </div>
      </div>
    `;
    modal.querySelectorAll("[data-lock-close]").forEach((el) => el.addEventListener("click", closeSheet));
    modal.querySelector("[data-go-prereq]")?.addEventListener("click", (e) => {
      const targetId = e.currentTarget.dataset.goPrereq;
      const targetNode = nodes.find((n) => n.id === targetId);
      closeSheet();
      if (targetNode) {
        onOpenTopic(targetNode.id, isRu ? targetNode.title_ru : targetNode.title_en);
      }
    });
  }

  // Clicking an unlocked topic opens its dedicated feed; locked topics NEVER open and show unlock rules!
  container.querySelectorAll("[data-topic-id]").forEach((nodeBtn) => {
    nodeBtn.addEventListener("click", () => {
      if (moved) return;
      const node = nodes.find((n) => n.id === nodeBtn.dataset.topicId);
      if (!node) return;
      if (node.state === "locked" || node.is_locked) {
        haptic("warning");
        showLockedTopicSheet(node);
        return;
      }
      haptic("selection");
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

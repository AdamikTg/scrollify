import { api, haptic } from "../api.js";
import { attachSafeImgFallback, topicIllustrationUrl } from "../icons.js";
import { escapeHtml } from "../vfx.js";

/**
 * Radial "Кружочки" Constellation Knowledge Map
 * Modeled directly on the user's uploaded reference photo:
 * - Central root hub (Tier 0) -> Primary topic hubs (Tier 1) -> Subtopic satellites (Tier 2)
 * - Crisp straight SVG connecting lines, generous breathing room, pan & zoom controls
 * - 5 visual states: not_started, available, in_progress, completed, needs_review
 */
export async function renderMaterialsScreen({ container, state, t, onOpenTopic }) {
  const data = await api.getMap();
  const nodes = data.nodes || [];
  const isRu = state.bootstrap.user.ui_language === "ru";

  const CENTER = 550;
  const MAX_R = 390;

  // Compute radial (x, y) coordinates from topics.json angle_deg & radius_factor
  const coords = new Map();
  nodes.forEach((n) => {
    if (n.tier === 0) {
      coords.set(n.id, { x: CENTER, y: CENTER });
    } else {
      const rad = ((Number(n.angle_deg || 0) - 90) * Math.PI) / 180;
      const dist = Number(n.radius_factor || (n.tier === 1 ? 0.46 : 0.88)) * MAX_R;
      coords.set(n.id, {
        x: Math.round(CENTER + Math.cos(rad) * dist),
        y: Math.round(CENTER + Math.sin(rad) * dist),
      });
    }
  });

  // Build SVG connecting lines matching parent_id hierarchy
  const linesSvg = nodes
    .filter((n) => n.parent_id && coords.has(n.parent_id))
    .map((n) => {
      const a = coords.get(n.parent_id);
      const b = coords.get(n.id);
      const active = n.state === "completed" || n.state === "in_progress";
      return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${active ? "#557DB5" : "var(--border-strong)"}" stroke-width="${active ? 2.4 : 1.6}" stroke-linecap="round" opacity="${active ? 0.85 : 0.65}" />`;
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
        <span class="legend-pill"><span class="legend-dot" style="background:var(--border-strong)"></span>${t("st_not_started")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--brand-primary)"></span>${t("st_available")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:#7FA6DE"></span>${t("st_in_progress")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--success)"></span>${t("st_completed")}</span>
        <span class="legend-pill"><span class="legend-dot" style="background:var(--warning)"></span>${t("st_needs_review")}</span>
      </div>

      <div class="map-canvas-wrap" id="map-canvas-wrap">
        <div class="map-world" id="map-world">
          <svg class="map-lines-svg" viewBox="0 0 1100 1100">${linesSvg}</svg>
          ${nodes
            .map((n) => {
              const p = coords.get(n.id) || { x: CENTER, y: CENTER };
              const label = isRu ? n.title_ru : n.title_en;
              let innerVisual = "";
              if (n.tier === 0) {
                // Crisp circular US flag for English (ru_en), Russian flag for Russian (en_ru)
                innerVisual =
                  data.direction === "ru_en"
                    ? `<svg viewBox="0 0 64 64" width="88" height="88" style="border-radius:50%;display:block" aria-hidden="true">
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
                    : `<svg viewBox="0 0 64 64" width="88" height="88" style="border-radius:50%;display:block" aria-hidden="true">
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
              return `
                <button type="button" class="map-node tier-${n.tier} state-${n.state}" data-topic-id="${n.id}" style="left:${p.x}px;top:${p.y}px">
                  <span class="map-circle">${innerVisual}</span>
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
    scale = Math.min(0.68, Math.max(0.36, Math.min((w - 34) / 960, (h - 210) / 960)));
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
    const nextScale = Math.max(0.38, Math.min(1.45, scale * factor));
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

  // Clicking any topic circle jumps directly into a dedicated vertical scrollable feed for that topic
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

function openTopicSheet(node, isRu, t, onOpenTopic) {
  const modal = document.getElementById("modal-root");
  if (!modal) return;
  const title = isRu ? node.title_ru : node.title_en;
  const desc = isRu ? node.description_ru : node.description_en;

  modal.classList.remove("hidden");
  modal.innerHTML = `
    <div class="modal-sheet">
      <div class="modal-handle"></div>
      <div style="display:flex;align-items:center;gap:14px;margin-bottom:14px">
        <div class="saved-topic-circle" style="width:64px;height:64px;flex-shrink:0">
          <img src="${topicIllustrationUrl(node.icon_key)}" alt="" data-sheet-art="${node.icon_key}" style="width:42px;height:42px;object-fit:contain" />
        </div>
        <div>
          <h2 style="font-size:21px;margin-bottom:3px">${escapeHtml(title)}</h2>
          <div style="font-size:13px;color:var(--text-secondary)">${t("st_" + node.state)} · ${node.total_materials} ${t("map_cards_count")}</div>
        </div>
      </div>
      ${desc ? `<p style="font-size:14px;color:var(--text-secondary);margin:0 0 14px">${escapeHtml(desc)}</p>` : ""}
      <div class="skill-bar-track" style="margin-bottom:18px"><div class="skill-bar-fill" style="width:${node.progress_pct}%"></div></div>
      <button type="button" class="btn btn-primary btn-full" data-start-topic>${t("map_open_topic")}</button>
    </div>
  `;
  modal.querySelectorAll("[data-sheet-art]").forEach((img) => attachSafeImgFallback(img, "topic", img.dataset.sheetArt));
  const close = () => {
    modal.classList.add("hidden");
    modal.innerHTML = "";
  };
  modal.onclick = (e) => {
    if (e.target === modal) close();
  };
  modal.querySelector("[data-start-topic]")?.addEventListener("click", () => {
    close();
    onOpenTopic(node.id, title);
  });
}

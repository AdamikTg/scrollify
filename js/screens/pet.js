import { api, haptic } from "../api.js?v=1796739269";
import { attachSafeImgFallback, buildFallbackSvgUrl } from "../icons.js?v=1796739269";
import { escapeHtml, showToast } from "../vfx.js?v=1796739269";

/**
 * Virtual Capybara Pet Screen (Premium-exclusive):
 * - Free user -> calm inviting Premium lock screen (preserves data if expired!)
 * - First Premium entry -> naming flow
 * - Main centered hero Capybara with anchor-based real-time layered accessories (max 3, slot-safe) & toys (max 2)
 * - Tap-to-pet animation (blush squish + rising heart)
 * - 8 growth stages driven by educational XP & auto-feeding
 * - Shop with live try-on preview before purchase + Storage
 */
const ASSET_VER = "36";

/**
 * Pixel-calibrated per-item worn anchors in % of the 512x512 Capybara body wrap.
 * Every sprite is 1:1 square (512x512) rendered with object-fit: contain -> ZERO stretching!
 * Because all 8 capybara stage sprites share the exact silhouette bbox (60,26,451,486),
 * these anchors lock cleanly onto her crown and neck across ALL 8 stages.
 */
const WORN_ITEM_FIT = {
  acc_yuzu_hat: { x: 49.0, y: 2.2, size: 27, z: 6, rotate: 0 },
  acc_bucket_hat: { x: 48.0, y: 3.8, size: 55, z: 6, rotate: 0 },
  acc_grad_cap: { x: 49.2, y: 1.8, size: 50, z: 6, rotate: 0 },
  acc_blue_scarf: { x: 46.8, y: 63.4, size: 61, z: 5, rotate: 0 },
  acc_bowtie: { x: 43.2, y: 55.6, size: 31, z: 5, rotate: 0 },
};

/**
 * Floor-grounded toy sizing & offsets. Toys render strictly BEHIND the capybara (z-index 1 vs 3)
 * with dedicated ground contact shadows sitting on the exact same floor plane as her feet.
 */
const TOY_ITEM_FIT = {
  toy_paper_boat: { size: 86, shadowW: 70, insetLeft: 10, insetRight: 8, flipLeft: false },
  toy_rubber_duck: { size: 74, shadowW: 58, insetLeft: 14, insetRight: 12, flipLeft: true },
  toy_orange_ball: { size: 70, shadowW: 52, insetLeft: 16, insetRight: 14, flipLeft: false },
  toy_mini_book: { size: 74, shadowW: 56, insetLeft: 14, insetRight: 12, flipLeft: false },
};

function withAssetVer(url) {
  if (!url) return "";
  return url.includes("?") ? `${url}&v=${ASSET_VER}` : `${url}?v=${ASSET_VER}`;
}

function getStageFaceConfig(stage) {
  const s = Number(stage || 1);
  if (s >= 3 && s <= 5) {
    return { cx: 263.5, cy: 127.5, bx: 279.0, by: 167.5, fur: "#d0864c", eye: "#472620" };
  }
  return { cx: 262.5, cy: 127.0, bx: 278.5, by: 166.5, fur: "#d28a51", eye: "#492821" };
}

function buildCapyFaceRigSvg(stage) {
  const { cx, cy, bx, by, fur, eye } = getStageFaceConfig(stage);
  const clipId = `capy-eye-clip-${Number(stage || 1)}`;
  const blushGradId = `capy-blush-grad-${Number(stage || 1)}`;
  return `
    <svg class="capy-face-rig" data-capy-face-rig viewBox="0 0 512 512" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <defs>
        <clipPath id="${clipId}">
          <circle cx="${cx}" cy="${cy}" r="21.5" />
        </clipPath>
        <radialGradient id="${blushGradId}" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#F67F72" stop-opacity="0.92" />
          <stop offset="68%" stop-color="#F67F72" stop-opacity="0.45" />
          <stop offset="100%" stop-color="#F67F72" stop-opacity="0" />
        </radialGradient>
      </defs>

      <!-- Warm cheek blush bloom (positioned directly over existing cheek oval) -->
      <ellipse data-capy-blush cx="${bx}" cy="${by}" rx="31" ry="18" fill="url(#${blushGradId})" opacity="0" />

      <!-- Seamless eyelid curtain clipped to eye socket (matches exact surrounding caramel fur) -->
      <g clip-path="url(#${clipId})">
        <rect data-capy-upper-lid x="${cx - 24}" y="${cy - 22}" width="48" height="0" fill="${fur}" opacity="0" />
        <rect data-capy-lower-lid x="${cx - 24}" y="${cy + 23}" width="48" height="0" fill="${fur}" opacity="0" />
      </g>

      <!-- Continuous morphing eyelid crease -> joyful happy closed-eye arc -->
      <path data-capy-eye-arc d="" stroke="${eye}" stroke-width="6.5" stroke-linecap="round" fill="none" opacity="0" />

      <!-- Stage 2: Single small crisp flat-vector heart beside upper-right of head -->
      <g data-capy-heart opacity="0" transform="translate(392 98) scale(0.95)">
        <path d="M0 22C0 22 -25 5.6 -25 -10.5C-25 -19.2 -18.2 -25.5 -10.2 -25.5C-5.4 -25.5 -1.8 -22.9 0 -19.6C1.8 -22.9 5.4 -25.5 10.2 -25.5C18.2 -25.5 25 -19.2 25 -10.5C25 5.6 0 22 0 22Z" fill="#F26D7D" />
        <path d="M-14.2 -13C-12.7 -16.4 -9.8 -18.1 -6.4 -17.8" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round" opacity="0.72" />
      </g>
    </svg>
  `;
}

export async function renderPetScreen({ container, state, t, signal = undefined, isStale = null, onOpenPaywall }) {
  let data = await api.getPet({ signal });
  if (isStale?.()) return () => {};

  let previewItem = null; // Live try-on item before buying!
  let activeCategoryTab = "accessories"; // Persists chosen top tab ("accessories" | "rugs")
  let activeRafId = null;

  function render() {
    if (activeRafId) {
      cancelAnimationFrame(activeRafId);
      activeRafId = null;
    }
    // 1. Locked for Free Users
    if (!data.unlocked) {
      container.innerHTML = `
        <div class="pet-screen">
          <div class="empty-state-box">
            <img src="./assets/mascot/capybara_paywall.png" alt="Capybara" data-safe-mascot />
            <h1 class="flow-heading" style="font-size:23px">${t("pet_locked_title")}</h1>
            <p class="flow-sub" style="max-width:300px">${t("pet_locked_desc")}</p>
            <button type="button" class="btn btn-primary" data-unlock-pet>⭐ ${t("btn_open_premium")}</button>
          </div>
        </div>
      `;
      container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
      container.querySelector("[data-unlock-pet]")?.addEventListener("click", () => onOpenPaywall?.());
      return;
    }

    const pet = data.pet;

    // 2. First-Time Naming Flow
    if (!pet.name) {
      container.innerHTML = `
        <div class="pet-screen" style="justify-content:center">
          <div class="flow-mascot-box">
            <img class="flow-mascot-img is-large" src="./assets/mascot/capybara_master.png" alt="Capybara" data-safe-mascot />
          </div>
          <h1 class="flow-heading" style="text-align:center">${t("pet_name_title")}</h1>
          <p class="flow-sub" style="text-align:center">${t("pet_name_desc")}</p>
          <form id="pet-name-form" style="display:flex;flex-direction:column;gap:12px">
            <input type="text" class="scrollify-input" id="pet-name-input" maxlength="28" placeholder="${t("pet_name_placeholder")}" required />
            <button type="submit" class="btn btn-primary btn-full">${t("pet_name_save")}</button>
          </form>
        </div>
      `;
      container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
      container.querySelector("#pet-name-form")?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const name = container.querySelector("#pet-name-input").value.trim();
        if (!name) return;
        haptic("success");
        data = await api.namePet(name);
        render();
      });
      return;
    }

    // 3. Merge equipped items + optional live preview item
    const anchors = pet.anchors || {
      head: { x: 50, y: 20, scale: 1 },
      eyes: { x: 50, y: 36, scale: 1 },
      neck: { x: 50, y: 58, scale: 1 },
      toy_left: { x: 16, y: 78, scale: 1 },
      toy_right: { x: 84, y: 78, scale: 1 },
    };

    const activeAcc = { ...(pet.equipped_accessories || {}) };
    delete activeAcc.eyes;
    delete activeAcc.rug;
    const activeToys = [...(pet.equipped_toys || [])];
    let activeRugId = pet.equipped_rug || null;
    if (previewItem) {
      if (previewItem.type === "rug") {
        activeRugId = previewItem.id;
      } else if (previewItem.type === "accessory") {
        activeAcc[previewItem.slot] = previewItem.id;
      } else if (!activeToys.includes(previewItem.id)) {
        if (activeToys.length >= 2) activeToys[1] = previewItem.id;
        else activeToys.push(previewItem.id);
      }
    }

    const itemById = new Map((data.shop || []).map((it) => [it.id, it]));
    const activeRugItem = activeRugId ? itemById.get(activeRugId) : null;
    const rugLayerHtml = activeRugItem
      ? `<div class="capy-rug-layer" data-capy-rug aria-hidden="true"><img class="capy-rug-img" src="${withAssetVer(activeRugItem.image)}" alt="${escapeHtml(activeRugItem.name)}" /></div>`
      : "";

    const accLayersHtml = Object.entries(activeAcc)
      .map(([slot, itemId]) => {
        const it = itemById.get(itemId);
        if (!it || it.slot === "eyes" || it.type === "rug") return "";
        const fit = WORN_ITEM_FIT[itemId] || {
          x: anchors[slot]?.x ?? 50,
          y: anchors[slot]?.y ?? 30,
          size: slot === "head" ? 44 : 54,
          z: slot === "head" ? 6 : 5,
          rotate: 0,
        };
        const rotCss = fit.rotate ? ` rotate(${fit.rotate}deg)` : "";
        return `<img class="capy-layer-item slot-${slot}" src="${withAssetVer(it.image)}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" style="left:${fit.x}%;top:${fit.y}%;width:${fit.size}%;height:${fit.size}%;z-index:${fit.z};transform:translate(-50%,-50%)${rotCss}" />`;
      })
      .join("");

    const toyLayersHtml = activeToys
      .slice(0, 2)
      .map((toyId, idx) => {
        const it = itemById.get(toyId);
        if (!it) return "";
        const tf = TOY_ITEM_FIT[toyId] || { size: 74, shadowW: 56, insetLeft: 14, insetRight: 12, flipLeft: false };
        const isLeft = idx === 0;
        const sideStyle = isLeft ? `left:${tf.insetLeft}px;` : `right:${tf.insetRight}px;`;
        const flipStyle = isLeft && tf.flipLeft ? "transform:scaleX(-1);" : "";
        return `
          <div class="capy-toy-wrap ${isLeft ? "is-left" : "is-right"}" style="${sideStyle}width:${tf.size}px;height:${tf.size}px;">
            <div class="capy-toy-shadow" style="width:${tf.shadowW}px;"></div>
            <img class="capy-layer-item slot-toy" src="${withAssetVer(it.image)}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" style="${flipStyle}" />
          </div>
        `;
      })
      .join("");

    // Growth progress bar calculation
    const curMin = pet.current_stage_min_xp || 0;
    const nextXp = pet.next_stage_xp;
    const xpPct = nextXp ? Math.min(100, Math.round(((pet.xp - curMin) / Math.max(1, nextXp - curMin)) * 100)) : 100;

    container.innerHTML = `
      <div class="pet-screen">
        <div class="pet-topbar">
          <div>
            <div class="pet-name-heading">${escapeHtml(pet.name)}</div>
            <div class="pet-stage-sub">${t("pet_stage_label")} ${pet.stage} ${t("pet_of_8")} · ${escapeHtml(pet.stage_name)}</div>
          </div>
          <div class="oranges-pill tabular">
            <img src="./assets/pet/items/orange_currency.png" data-orange-icon alt="" style="width:18px;height:18px;object-fit:contain" />
            <span>${data.oranges_balance}</span>
          </div>
        </div>

        ${
          previewItem
            ? `<div class="shop-preview-banner">
                 <div style="flex:1;font-size:13px"><strong>${t("pet_previewing")}</strong> ${escapeHtml(previewItem.name)}</div>
                 <button type="button" class="btn-ghost" style="min-height:32px;font-size:12px;color:var(--brand-primary)" data-clear-preview>${t("pet_clear_preview")}</button>
               </div>`
            : ""
        }

        <div class="pet-stage-card">
          <div class="pet-stage-header">
            <div class="pet-emotion-badge">${t("emo_" + pet.emotion)}</div>
            <div class="pet-top-actions">
              <button type="button" class="pet-side-btn" data-open-shop aria-label="${t("pet_shop")}">
                <img src="${withAssetVer("./assets/pet/ui/shop_icon.png")}" alt="" class="pet-side-art" />
                <span>${t("pet_shop")}</span>
              </button>
              <button type="button" class="pet-side-btn" data-open-storage aria-label="${t("pet_storage")}">
                <img src="${withAssetVer("./assets/pet/ui/storage_icon.png")}" alt="" class="pet-side-art" />
                <span>${t("pet_storage")}</span>
              </button>
            </div>
          </div>

          <div class="capy-compositor" id="capy-compositor" role="button" tabindex="0" aria-label="${t("pet_tap_hint")}">
            ${rugLayerHtml}
            <div class="capy-toys-back" aria-hidden="true">${toyLayersHtml}</div>
            <div class="capy-shadow-pad" data-capy-shadow></div>
            <div class="capy-rig" data-capy-rig>
              <div class="capy-body-wrap">
                <img class="capy-base-img" src="${pet.stage_image || "./assets/mascot/capybara_master.png"}" alt="${escapeHtml(pet.name)}" data-safe-mascot decoding="async" />
                ${buildCapyFaceRigSvg(pet.stage)}
                ${accLayersHtml}
              </div>
            </div>
          </div>

          <div style="font-size:12px;color:var(--text-tertiary);margin-top:8px">${t("pet_tap_hint")}</div>
        </div>

        <div class="pet-growth-card">
          <div class="pet-growth-row">
            <span style="font-weight:500">${t("pet_stage_label")} ${pet.stage} ${t("pet_of_8")}</span>
            <span class="tabular" style="color:var(--text-secondary)">${nextXp ? `${pet.xp} / ${nextXp} XP` : t("pet_max_stage")}</span>
          </div>
          <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${xpPct}%"></div></div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    container.querySelectorAll("[data-orange-icon]").forEach((el) => attachSafeImgFallback(el, "orange", "orange"));
    container.querySelectorAll("[data-item-fallback]").forEach((el) => attachSafeImgFallback(el, "topic", el.dataset.itemFallback));

    container.querySelector("[data-clear-preview]")?.addEventListener("click", () => {
      previewItem = null;
      render();
    });

    // Tap Capybara -> seamless single-character 60fps animation (zero image swapping, zero overlap):
    // Stage 1: Capybara smoothly melts with affection & closes her eye (continuous eyelid descent -> happy arc + warm blush + soft squish)
    // Stage 2: Small heart gently appears beside her head
    // Return: Naturally opens her eye and relaxes back to original neutral state
    const comp = container.querySelector("#capy-compositor");
    const rigEl = comp?.querySelector("[data-capy-rig]");
    const shadowEl = comp?.querySelector("[data-capy-shadow]");
    const baseImg = comp?.querySelector(".capy-base-img");
    const faceSvg = comp?.querySelector("[data-capy-face-rig]");
    const upperLidEl = faceSvg?.querySelector("[data-capy-upper-lid]");
    const lowerLidEl = faceSvg?.querySelector("[data-capy-lower-lid]");
    const eyeArcEl = faceSvg?.querySelector("[data-capy-eye-arc]");
    const blushEl = faceSvg?.querySelector("[data-capy-blush]");
    const heartEl = faceSvg?.querySelector("[data-capy-heart]");

    const stageCfg = getStageFaceConfig(pet.stage);
    const neutralSrc = pet.stage_image || "./assets/mascot/capybara_master.png";

    // Preload & decode the stage asset cleanly and sample exact local fur color once ready
    // so eyelid tone matches the rendered sprite with zero seam or brightness drift.
    let assetReady = false;
    function syncExactFurTone(img) {
      if (!img || !img.naturalWidth || !upperLidEl || !lowerLidEl) return;
      try {
        const cvs = document.createElement("canvas");
        cvs.width = 512;
        cvs.height = 512;
        const ctx = cvs.getContext("2d", { willReadFrequently: true });
        if (!ctx) return;
        ctx.drawImage(img, 0, 0, 512, 512);
        const px = ctx.getImageData(Math.round(stageCfg.cx), Math.max(0, Math.round(stageCfg.cy - 24)), 1, 1).data;
        if (px[3] > 230) {
          const hex = `#${[px[0], px[1], px[2]].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
          upperLidEl.setAttribute("fill", hex);
          lowerLidEl.setAttribute("fill", hex);
        }
      } catch {
        // Fallback to pre-measured exact per-stage hex already set in SVG
      }
    }

    const preImg = new Image();
    preImg.src = neutralSrc;
    const readyPromise = (typeof preImg.decode === "function" ? preImg.decode() : Promise.resolve())
      .catch(() => {})
      .then(() => {
        assetReady = true;
        syncExactFurTone(preImg.naturalWidth ? preImg : baseImg);
      });
    if (baseImg?.complete && baseImg.naturalWidth) {
      assetReady = true;
      syncExactFurTone(baseImg);
    } else if (baseImg) {
      baseImg.addEventListener("load", () => {
        assetReady = true;
        syncExactFurTone(baseImg);
      }, { once: true });
    }

    function playPetChime() {
      if (!state.bootstrap?.user?.tts_enabled) return;
      try {
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        const ctx = new Ctx();
        const now = ctx.currentTime;
        [523.25, 659.25].forEach((freq, idx) => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, now + idx * 0.08);
          gain.gain.setValueAtTime(0.001, now + idx * 0.08);
          gain.gain.exponentialRampToValueAtTime(0.16, now + idx * 0.08 + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.08 + 0.24);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(now + idx * 0.08);
          osc.stop(now + idx * 0.08 + 0.26);
        });
      } catch {
        // ignore audio restrictions
      }
    }

    const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
    const easeOutCubic = (t) => 1 - Math.pow(1 - clamp01(t), 3);
    const easeInOutCubic = (t) => {
      const x = clamp01(t);
      return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
    };
    const easeOutBack = (t) => {
      const x = clamp01(t);
      const c1 = 1.45;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    };

    const TOTAL_MS = 1700;
    let isAnimating = false;

    function resetPose() {
      if (rigEl) rigEl.style.transform = "";
      if (shadowEl) shadowEl.style.transform = "";
      if (upperLidEl) {
        upperLidEl.setAttribute("height", "0");
        upperLidEl.setAttribute("opacity", "0");
      }
      if (lowerLidEl) {
        lowerLidEl.setAttribute("y", String(stageCfg.cy + 23));
        lowerLidEl.setAttribute("height", "0");
        lowerLidEl.setAttribute("opacity", "0");
      }
      if (eyeArcEl) {
        eyeArcEl.setAttribute("opacity", "0");
        eyeArcEl.setAttribute("d", "");
      }
      if (blushEl) {
        blushEl.setAttribute("opacity", "0");
        blushEl.setAttribute("transform", "");
      }
      if (heartEl) {
        heartEl.setAttribute("opacity", "0");
        heartEl.setAttribute("transform", "translate(386 102) scale(0.74)");
      }
    }

    function applyFrame(elapsed, reducedMotion) {
      const { cx, cy, bx, by } = stageCfg;

      // ---- 1. Continuous Eye Close (0..320ms), Cozy Hold (320..1240ms), Smooth Open (1240..1580ms) ----
      let closeP = 0;
      if (elapsed < 320) {
        closeP = easeInOutCubic(elapsed / 320);
      } else if (elapsed < 1240) {
        closeP = 1;
      } else if (elapsed < 1580) {
        closeP = 1 - easeInOutCubic((elapsed - 1240) / 340);
      } else {
        closeP = 0;
      }

      // Upper eyelid descends smoothly from top of eye (cy - 22) to full cover (cy + 22)
      // while lower cheek lifts subtly — no double-easing so every intermediate frame is legible.
      const lidTop = cy - 22;
      const cover = clamp01(closeP / 0.64);
      const upperH = 44 * cover;
      const lowerLift = 9.5 * clamp01((closeP - 0.16) / 0.50);

      if (upperLidEl) {
        upperLidEl.setAttribute("y", lidTop.toFixed(2));
        upperLidEl.setAttribute("height", upperH.toFixed(2));
        upperLidEl.setAttribute("opacity", closeP > 0.005 ? "1" : "0");
      }
      if (lowerLidEl) {
        lowerLidEl.setAttribute("y", (cy + 22 - lowerLift).toFixed(2));
        lowerLidEl.setAttribute("height", (lowerLift + 2).toFixed(2));
        lowerLidEl.setAttribute("opacity", lowerLift > 0.05 ? "1" : "0");
      }

      // Morphing lash crease -> joyful upturned happy arc (⌒) once lid covers pupil
      if (eyeArcEl) {
        if (closeP > 0.22) {
          const arcAlpha = clamp01((closeP - 0.22) / 0.24);
          const smileT = easeInOutCubic(clamp01((closeP - 0.54) / 0.46));
          const halfW = 13.5 + 5.0 * clamp01((closeP - 0.22) / 0.42);
          const x0 = cx - halfW;
          const x1 = cx + halfW + 0.8;
          const lidEdgeY = Math.min(cy + 5.2, lidTop + upperH);
          const yEnd = lidEdgeY * (1 - smileT) + (cy + 5.4) * smileT;
          // At smileT=0 gentle downward/flat lid edge; at smileT=1 warm upturned Duolingo smile arc!
          const ctrlY = yEnd + 2.6 * (1 - smileT) - 21.5 * smileT;
          eyeArcEl.setAttribute(
            "d",
            `M ${x0.toFixed(1)} ${yEnd.toFixed(1)} Q ${cx.toFixed(1)} ${ctrlY.toFixed(1)} ${x1.toFixed(1)} ${(yEnd - 1.2 * smileT).toFixed(1)}`
          );
          eyeArcEl.setAttribute("opacity", arcAlpha.toFixed(3));
        } else {
          eyeArcEl.setAttribute("opacity", "0");
        }
      }

      // ---- 2. Warm Rosy Cheek Blush Bloom (60..360ms in, 1220..1580ms out) ----
      let blushP = 0;
      if (elapsed >= 60 && elapsed < 360) {
        blushP = easeOutCubic((elapsed - 60) / 300);
      } else if (elapsed >= 360 && elapsed < 1220) {
        blushP = 1;
      } else if (elapsed >= 1220 && elapsed < 1580) {
        blushP = 1 - easeInOutCubic((elapsed - 1220) / 360);
      }
      if (blushEl) {
        const bScale = 0.94 + 0.15 * blushP;
        const bLift = -2.2 * blushP;
        blushEl.setAttribute("opacity", (0.56 * blushP).toFixed(3));
        blushEl.setAttribute(
          "transform",
          `translate(${bx} ${(by + bLift).toFixed(2)}) scale(${bScale.toFixed(3)}) translate(${-bx} ${-by})`
        );
      }

      // ---- 3. Organic Duolingo Squash-and-Stretch & Cozy Lean (rooted to bottom, zero jump) ----
      if (!reducedMotion && rigEl) {
        let sx = 1;
        let sy = 1;
        let ty = 0;
        let rot = 0;
        if (elapsed < 190) {
          // Soft cushion squish down & affectionate tilt
          const p = easeOutCubic(elapsed / 190);
          sx = 1 + 0.042 * p;
          sy = 1 - 0.044 * p;
          ty = 2.6 * p;
          rot = -2.4 * p;
        } else if (elapsed < 420) {
          // Gentle settle into warm cozy hold
          const p = easeInOutCubic((elapsed - 190) / 230);
          sx = 1.042 - 0.020 * p;
          sy = 0.956 + 0.022 * p;
          ty = 2.6 - 1.3 * p;
          rot = -2.4 + 0.5 * p;
        } else if (elapsed < 1220) {
          // Calm cozy hold with barely-there organic softness
          const holdT = (elapsed - 420) / 800;
          const micro = Math.sin(holdT * Math.PI);
          sx = 1.022 + 0.005 * micro;
          sy = 0.978 - 0.005 * micro;
          ty = 1.3 + 0.3 * micro;
          rot = -1.9 - 0.25 * micro;
        } else if (elapsed < 1560) {
          // Smooth natural rise with subtle elastic rebound
          const p = easeInOutCubic((elapsed - 1220) / 340);
          const rebound = Math.sin(p * Math.PI) * 0.009;
          sx = 1.022 * (1 - p) + 1.0 * p - rebound;
          sy = 0.978 * (1 - p) + 1.0 * p + rebound;
          ty = 1.3 * (1 - p) - 0.5 * Math.sin(p * Math.PI);
          rot = -1.9 * (1 - p) + 0.35 * Math.sin(p * Math.PI);
        } else {
          // Final micro-settle to exact identity
          const p = easeOutCubic((elapsed - 1560) / (TOTAL_MS - 1560));
          sx = 1;
          sy = 1;
          ty = 0;
          rot = 0 * p;
        }
        rigEl.style.transform = `translate3d(0, ${ty.toFixed(2)}px, 0) scale(${sx.toFixed(4)}, ${sy.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`;
        if (shadowEl) {
          const shadowScale = 1 + (sx - 1) * 1.35;
          shadowEl.style.transform = `scaleX(${shadowScale.toFixed(4)})`;
        }
      }

      // ---- 4. Stage 2: Small Heart Smoothly Appears Beside Her Head (360..1300ms) ----
      if (heartEl) {
        if (elapsed >= 360 && elapsed <= 1300) {
          const hElapsed = elapsed - 360;
          const hTotal = 940;
          const driftP = easeOutCubic(hElapsed / hTotal);

          let hAlpha = 1;
          let hScale = 1;
          if (hElapsed < 250) {
            const pIn = hElapsed / 250;
            hAlpha = easeOutCubic(pIn);
            hScale = 0.72 + 0.28 * easeOutBack(pIn);
          } else if (hElapsed > 680) {
            const pOut = (hElapsed - 680) / 260;
            hAlpha = 1 - easeInOutCubic(pOut);
            hScale = 1.0 - 0.08 * easeInOutCubic(pOut);
          }

          const hx = 392 + 16 * driftP;
          const hy = reducedMotion ? 76 : 98 - 40 * driftP;
          const hRot = reducedMotion ? 4 : -10 + 18 * easeOutCubic(clamp01(hElapsed / 380)) - 5 * driftP;
          heartEl.setAttribute("opacity", clamp01(hAlpha).toFixed(3));
          heartEl.setAttribute(
            "transform",
            `translate(${hx.toFixed(2)} ${hy.toFixed(2)}) rotate(${hRot.toFixed(2)}) scale(${hScale.toFixed(3)})`
          );
        } else {
          heartEl.setAttribute("opacity", "0");
        }
      }
    }

    async function triggerPetAnimation() {
      // Strict non-overlapping guard: ignore repeated taps until current cycle finishes cleanly
      if (isAnimating) return;
      isAnimating = true;

      if (!assetReady) {
        await readyPromise;
      }

      haptic("light");
      playPetChime();
      api.interactPet().catch(() => {});

      const reducedMotion =
        document.documentElement.classList.contains("reduced-motion") ||
        window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;

      const startTs = performance.now();

      function tick(now) {
        const elapsed = now - startTs;
        if (elapsed >= TOTAL_MS) {
          resetPose();
          isAnimating = false;
          activeRafId = null;
          return;
        }
        applyFrame(elapsed, reducedMotion);
        activeRafId = requestAnimationFrame(tick);
      }

      activeRafId = requestAnimationFrame(tick);
    }

    comp?.addEventListener("click", triggerPetAnimation);
    comp?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        triggerPetAnimation();
      }
    });

    container.querySelector("[data-open-shop]")?.addEventListener("click", () => openShopOrStorage("shop"));
    container.querySelector("[data-open-storage]")?.addEventListener("click", () => openShopOrStorage("storage"));
  }

  function openShopOrStorage(mode) {
    const modal = document.getElementById("modal-root");
    if (!modal) return;
    let firstDraw = true;

    function getItemCategory(it) {
      if (it?.category === "rugs" || it?.type === "rug") return "rugs";
      return "accessories";
    }

    function getEquipLabel(it) {
      if (it.type === "rug") return it.equipped ? t("pet_remove_rug") : t("pet_place_rug");
      if (it.type === "toy") return it.equipped ? t("pet_remove_toy") : t("pet_place_toy");
      return it.equipped ? t("pet_unequip") : t("pet_equip");
    }

    function closeModalSmooth() {
      modal.classList.add("is-closing");
      setTimeout(() => {
        modal.classList.add("hidden");
        modal.classList.remove("is-closing", "is-fullscreen");
        modal.innerHTML = "";
      }, 200);
    }

    function drawSheet() {
      const allItems = mode === "shop" ? data.shop || [] : data.storage || [];
      const accCount = allItems.filter((it) => getItemCategory(it) === "accessories").length;
      const rugCount = allItems.filter((it) => getItemCategory(it) === "rugs").length;
      const items = allItems.filter((it) => getItemCategory(it) === activeCategoryTab);

      const prevScroll = modal.querySelector(".pet-modal-scroll")?.scrollTop || 0;
      modal.classList.remove("hidden", "is-closing");
      modal.classList.add("is-fullscreen");
      modal.innerHTML = `
        <div class="modal-sheet is-fullscreen ${firstDraw ? "" : "is-settled"}">
          <div class="pet-modal-top">
            <div class="pet-modal-head">
              <div class="pet-modal-title-group">
                <button type="button" class="pet-modal-close" data-close-pet-modal aria-label="${t("btn_close")}">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                    <path d="M18 6L6 18M6 6l12 12"/>
                  </svg>
                </button>
                <h2 class="pet-modal-title">${mode === "shop" ? t("pet_shop") : t("pet_storage")}</h2>
              </div>
              <div class="oranges-pill tabular">
                <img src="./assets/pet/items/orange_currency.png" data-orange-icon alt="" style="width:16px;height:16px;object-fit:contain" />
                <span>${data.oranges_balance}</span>
              </div>
            </div>

            <div class="pet-cat-tabs" role="tablist" aria-label="${mode === "shop" ? t("pet_shop") : t("pet_storage")}">
              <button type="button" role="tab" aria-selected="${activeCategoryTab === "accessories" ? "true" : "false"}" class="pet-cat-tab ${activeCategoryTab === "accessories" ? "is-active" : ""}" data-pet-cat="accessories">
                <span>${t("pet_tab_accessories")}</span>
                <span class="pet-cat-count tabular">${accCount}</span>
              </button>
              <button type="button" role="tab" aria-selected="${activeCategoryTab === "rugs" ? "true" : "false"}" class="pet-cat-tab ${activeCategoryTab === "rugs" ? "is-active" : ""}" data-pet-cat="rugs">
                <span>${t("pet_tab_rugs")}</span>
                <span class="pet-cat-count tabular">${rugCount}</span>
              </button>
            </div>
          </div>

          <div class="pet-modal-scroll">
            ${
              !items.length
                ? `<div class="pet-modal-empty">
                     <p class="flow-sub" style="text-align:center;max-width:280px">${
                       activeCategoryTab === "rugs" ? t("pet_empty_rugs") : mode === "storage" ? t("pet_empty_accessories") : t("pet_empty_storage")
                     }</p>
                   </div>`
                : `<div class="shop-grid ${activeCategoryTab === "rugs" ? "is-rugs-grid" : ""}">
                    ${items
                      .map((it) => {
                        const isPreview = previewItem?.id === it.id;
                        const isRug = it.type === "rug";
                        const storageEntry = (data.storage || []).find((s) => s.id === it.id);
                        const isEquipped = Boolean(it.equipped || storageEntry?.equipped);
                        const enrichedItem = { ...it, equipped: isEquipped };

                        const actionBtn =
                          mode === "shop"
                            ? it.owned
                              ? `<button type="button" class="btn ${isEquipped ? "btn-secondary" : "btn-primary"} shop-card-cta" data-toggle-equip="${it.id}" data-equipped="${isEquipped ? "1" : "0"}">${getEquipLabel(enrichedItem)}</button>`
                              : `<button type="button" class="btn btn-primary shop-card-cta" data-buy-item="${it.id}" ${data.oranges_balance < it.price ? "disabled" : ""}>${t("pet_buy")} · ${it.price} 🍊</button>`
                            : `<button type="button" class="btn ${isEquipped ? "btn-secondary" : "btn-primary"} shop-card-cta" data-toggle-equip="${it.id}" data-equipped="${isEquipped ? "1" : "0"}">${getEquipLabel(enrichedItem)}</button>`;

                        return `
                          <div class="shop-item-card ${isRug ? "is-rug-card" : ""} ${isPreview ? "is-previewing" : ""} ${isEquipped ? "is-equipped" : ""}">
                            ${
                              mode === "shop" && it.owned
                                ? `<span class="shop-owned-pill">${t("pet_owned")}</span>`
                                : ""
                            }
                            <div class="shop-item-media ${isRug ? "is-rug" : ""}">
                              <img class="shop-item-img ${isRug ? "is-rug" : ""}" src="${withAssetVer(it.image)}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" />
                            </div>
                            <div class="shop-item-name">${escapeHtml(it.name)}</div>
                            <div class="shop-item-desc">${escapeHtml(it.description)}</div>
                            ${
                              mode === "shop" && !it.owned
                                ? `<button type="button" class="btn-ghost shop-try-btn" data-try-item="${it.id}">👁 ${t("pet_previewing").replace(":", "")}</button>`
                                : ""
                            }
                            ${actionBtn}
                          </div>`;
                      })
                      .join("")}
                  </div>`
            }
          </div>
        </div>
      `;

      firstDraw = false;
      const scrollEl = modal.querySelector(".pet-modal-scroll");
      if (scrollEl && prevScroll > 0) scrollEl.scrollTop = prevScroll;

      modal.querySelectorAll("[data-orange-icon]").forEach((el) => attachSafeImgFallback(el, "orange", "orange"));
      modal.querySelectorAll("[data-item-fallback]").forEach((el) => attachSafeImgFallback(el, "topic", el.dataset.itemFallback));

      modal.querySelector("[data-close-pet-modal]")?.addEventListener("click", () => {
        haptic("light");
        closeModalSmooth();
      });

      modal.querySelectorAll("[data-pet-cat]").forEach((tabBtn) =>
        tabBtn.addEventListener("click", () => {
          const nextCat = tabBtn.dataset.petCat;
          if (!nextCat || nextCat === activeCategoryTab) return;
          haptic("selection");
          activeCategoryTab = nextCat;
          drawSheet();
          const sc = modal.querySelector(".pet-modal-scroll");
          if (sc) sc.scrollTop = 0;
        })
      );

      modal.onclick = (e) => {
        if (e.target === modal) closeModalSmooth();
      };

      // Live Try-On before buying!
      modal.querySelectorAll("[data-try-item]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const item = (data.shop || []).find((x) => x.id === btn.dataset.tryItem);
          previewItem = item || null;
          closeModalSmooth();
          render();
        })
      );

      modal.querySelectorAll("[data-buy-item]").forEach((btn) =>
        btn.addEventListener("click", async () => {
          haptic("success");
          try {
            data = await api.buyItem(btn.dataset.buyItem);
            state.bootstrap.user.oranges_balance = data.oranges_balance;
            previewItem = null;
            render();
            drawSheet();
          } catch (err) {
            showToast({ title: t("pet_shop"), subtitle: err.message });
          }
        })
      );

      modal.querySelectorAll("[data-toggle-equip]").forEach((btn) =>
        btn.addEventListener("click", async () => {
          haptic("selection");
          const equip = btn.dataset.equipped !== "1";
          try {
            data = await api.equipItem(btn.dataset.toggleEquip, equip);
            previewItem = null;
            render();
            drawSheet();
          } catch (err) {
            showToast({ title: t("pet_storage"), subtitle: err.message });
          }
        })
      );
    }

    drawSheet();
  }

  render();
  return () => {
    if (activeRafId) {
      cancelAnimationFrame(activeRafId);
      activeRafId = null;
    }
  };
}

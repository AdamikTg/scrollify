import { api, haptic } from "../api.js";
import { attachSafeImgFallback, buildFallbackSvgUrl } from "../icons.js";
import { escapeHtml, showToast } from "../vfx.js";

/**
 * Virtual Capybara Pet Screen (Premium-exclusive):
 * - Free user -> calm inviting Premium lock screen (preserves data if expired!)
 * - First Premium entry -> naming flow
 * - Main centered hero Capybara with anchor-based real-time layered accessories (max 3, slot-safe) & toys (max 2)
 * - Tap-to-pet animation (blush squish + rising heart)
 * - 8 growth stages driven by educational XP & auto-feeding
 * - Shop with live try-on preview before purchase + Storage
 */
export async function renderPetScreen({ container, state, t, onOpenPaywall }) {
  let data = await api.getPet();

  let previewItem = null; // Live try-on item before buying!

  function render() {
    // 1. Locked for Free Users
    if (!data.unlocked) {
      container.innerHTML = `
        <div class="pet-screen">
          <div class="empty-state-box">
            <img src="/assets/mascot/capybara_paywall.png" alt="Capybara" data-safe-mascot />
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
            <img class="flow-mascot-img is-large" src="/assets/mascot/capybara_master.png" alt="Capybara" data-safe-mascot />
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
    const activeToys = [...(pet.equipped_toys || [])];
    if (previewItem) {
      if (previewItem.type === "accessory") {
        activeAcc[previewItem.slot] = previewItem.id;
      } else if (!activeToys.includes(previewItem.id)) {
        if (activeToys.length >= 2) activeToys[1] = previewItem.id;
        else activeToys.push(previewItem.id);
      }
    }

    const itemById = new Map((data.shop || []).map((it) => [it.id, it]));

    const accLayersHtml = Object.entries(activeAcc)
      .map(([slot, itemId]) => {
        const it = itemById.get(itemId);
        const pos = anchors[slot] || { x: 50, y: 30, scale: 1 };
        if (!it) return "";
        return `<img class="capy-layer-item slot-${slot}" src="${it.image}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" style="left:${pos.x}%;top:${pos.y}%;transform:translate(-50%,-50%) scale(${pos.scale})" />`;
      })
      .join("");

    const toyLayersHtml = activeToys
      .slice(0, 2)
      .map((toyId, idx) => {
        const it = itemById.get(toyId);
        const pos = idx === 0 ? anchors.toy_left : anchors.toy_right;
        if (!it || !pos) return "";
        return `<img class="capy-layer-item slot-toy" src="${it.image}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" style="left:${pos.x}%;top:${pos.y}%;transform:translate(-50%,-50%) scale(${pos.scale})" />`;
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
            <img src="/assets/pet/items/orange_currency.png" data-orange-icon alt="" style="width:18px;height:18px;object-fit:contain" />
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
          <div class="pet-emotion-badge">${t("emo_" + pet.emotion)}</div>

          <div class="pet-side-actions">
            <button type="button" class="pet-side-btn" data-open-shop aria-label="${t("pet_shop")}">
              <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                <!-- Shop icon: ZERO dark outlines, exact Tab Bar flat two-tone palette -->
                <rect x="7" y="16" width="26" height="18" rx="5.5" fill="#A8D8FB"/>
                <path d="M20 16H27.5C30.5 16 33 18.5 33 21.5V28.5C33 31.5 30.5 34 27.5 34H20V16Z" fill="#4A7AB5"/>
                <path d="M16 34V25.5C16 23.6 17.6 22 19.5 22H20.5C22.4 22 24 23.6 24 25.5V34H16Z" fill="#FFFFFF"/>
                <!-- Warm borderless scalloped awning -->
                <path d="M4.5 15L7.4 7.8C8 6.4 9.3 5.5 10.8 5.5H20V19C18 19 16.5 17.8 15.8 16.3C15.1 17.8 13.6 19 11.7 19C9.8 19 8.3 17.8 7.6 16.3C6.9 17.8 5.8 19 4.8 19C4.1 19 4 16.3 4.5 15Z" fill="#F5A623"/>
                <path d="M20 5.5H29.2C30.7 5.5 32 6.4 32.6 7.8L35.5 15C36 16.3 35.9 19 35.2 19C34.2 19 33.1 17.8 32.4 16.3C31.7 17.8 30.2 19 28.3 19C26.4 19 24.9 17.8 24.2 16.3C23.5 17.8 22 19 20 19V5.5Z" fill="#DC881B"/>
                <path d="M12.5 5.5H16.5V16.8C16.5 17.7 15.6 18.4 14.5 18.4C13.4 18.4 12.5 17.7 12.5 16.8V5.5Z" fill="#FFFDF8" opacity="0.92"/>
                <path d="M23.5 5.5H27.5V16.8C27.5 17.7 26.6 18.4 25.5 18.4C24.4 18.4 23.5 17.7 23.5 16.8V5.5Z" fill="#FFFDF8" opacity="0.82"/>
              </svg>
              <span>${t("pet_shop")}</span>
            </button>
            <button type="button" class="pet-side-btn" data-open-storage aria-label="${t("pet_storage")}">
              <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                <!-- Storage chest: ZERO dark outlines, exact two-tone warm amber/gold of tab_saved -->
                <path d="M6 17.5H20V33H11C8.2 33 6 30.8 6 28V17.5Z" fill="#EE9F27"/>
                <path d="M20 17.5H34V28C34 30.8 31.8 33 29 33H20V17.5Z" fill="#D5821A"/>
                <path d="M6 14C6 9.8 9.4 6.5 13.5 6.5H20V18H6V14Z" fill="#F7B342"/>
                <path d="M20 6.5H26.5C30.6 6.5 34 9.8 34 14V18H20V6.5Z" fill="#E39022"/>
                <rect x="6" y="16.4" width="28" height="2.8" fill="#B96E14" opacity="0.45"/>
                <rect x="16.2" y="13.5" width="7.6" height="9" rx="3" fill="#FFFDF8"/>
                <circle cx="20" cy="18" r="1.7" fill="#D5821A"/>
              </svg>
              <span>${t("pet_storage")}</span>
            </button>
          </div>

          <div class="capy-compositor" id="capy-compositor" role="button" tabindex="0" aria-label="${t("pet_tap_hint")}">
            <div class="capy-shadow-pad"></div>
            <img class="capy-base-img" src="${pet.stage_image || "/assets/mascot/capybara_master.png"}" alt="${escapeHtml(pet.name)}" data-safe-mascot />
            <img class="capy-wave-overlay" src="" alt="" aria-hidden="true" />
            ${accLayersHtml}
            ${toyLayersHtml}
          </div>

          <div style="font-size:12px;color:var(--text-tertiary);margin-top:6px">${t("pet_tap_hint")}</div>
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

    // Tap Capybara -> 1) capybara blushes & changes pose/expression + warm chime,
    // 2) heart floats gently beside her head, 3) returns calmly to neutral stage pose!
    const comp = container.querySelector("#capy-compositor");
    const baseImg = comp?.querySelector(".capy-base-img");
    const waveOverlay = comp?.querySelector(".capy-wave-overlay");
    let petTimer = null;
    let heartTimer = null;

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
          gain.gain.exponentialRampToValueAtTime(0.18, now + idx * 0.08 + 0.02);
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

    const neutralSrc = pet.stage_image || "/assets/mascot/capybara_master.png";
    const waveOnePawSrc = "/assets/moods/good.png";
    const waveBothSrc = "/assets/moods/ideal.png";
    const waveRigWebpUrl = "/assets/pet/anim/capy_wave_stage12.webp?v=3";
    let cachedWaveBlob = null;
    let activeObjectUrl = null;
    if (pet.stage <= 2) {
      fetch(waveRigWebpUrl)
        .then((r) => (r.ok ? r.blob() : null))
        .then((b) => {
          cachedWaveBlob = b;
        })
        .catch(() => {});
    }
    // Preload crisp 1:1 animation frames in memory so paw-wave plays with zero flicker!
    [neutralSrc, waveOnePawSrc, waveBothSrc].forEach((src) => {
      const pre = new Image();
      pre.src = src;
    });

    const phrasesRu = ["Умиляется!", "Машет лапкой!", "Уютно~", "Рада тебе!"];
    const phrasesEn = ["So happy!", "Waving hi!", "Cozy~", "Loves pats!"];
    let frameTimers = [];

    comp?.addEventListener("click", async () => {
      haptic("light");
      playPetChime();

      frameTimers.forEach((id) => clearTimeout(id));
      frameTimers = [];
      if (petTimer) clearTimeout(petTimer);
      if (heartTimer) clearTimeout(heartTimer);

      comp.querySelectorAll(".capy-pet-bubble").forEach((b) => b.remove());
      const bubble = document.createElement("div");
      bubble.className = "capy-pet-bubble";
      const pool = state.bootstrap.user.ui_language === "ru" ? phrasesRu : phrasesEn;
      bubble.textContent = pool[Math.floor(Math.random() * pool.length)];
      comp.appendChild(bubble);
      setTimeout(() => bubble.remove(), 1650);

      // Dual-layer zero-flicker Remotion animated WebP for stages 1-2:
      // baseImg NEVER changes src and stays visible right underneath waveOverlay!
      if (pet.stage <= 2 && waveOverlay && cachedWaveBlob) {
        if (activeObjectUrl) URL.revokeObjectURL(activeObjectUrl);
        activeObjectUrl = URL.createObjectURL(cachedWaveBlob);
        waveOverlay.src = activeObjectUrl;
        try {
          if (waveOverlay.decode) await waveOverlay.decode();
        } catch {
          // ignore decode error
        }
        comp.classList.add("is-remotion-playing");
        petTimer = setTimeout(() => {
          comp.classList.remove("is-remotion-playing");
        }, 1780);
      } else {
        comp.classList.remove("is-petted");
        void comp.offsetWidth;
        comp.classList.add("is-petted");

        if (baseImg) baseImg.src = waveOnePawSrc;
        frameTimers.push(
          setTimeout(() => {
            if (baseImg) baseImg.src = waveBothSrc;
          }, 340)
        );
        heartTimer = setTimeout(() => {
          const heartWrap = document.createElement("div");
          heartWrap.className = "capy-heart-float";
          heartWrap.innerHTML = `<svg viewBox="0 0 48 48" width="34" height="34" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M24 41C24 41 6 29.5 6 16.5C6 10.5 10.8 6 16.5 6C20 6 22.6 7.9 24 10.2C25.4 7.9 28 6 31.5 6C37.2 6 42 10.5 42 16.5C42 29.5 24 41 24 41Z" fill="#F26D7D"/><path d="M14 14.5C15 12 17.2 10.8 19.5 11" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" opacity="0.65"/></svg>`;
          comp.appendChild(heartWrap);
          setTimeout(() => heartWrap.remove(), 1180);
        }, 240);
        frameTimers.push(
          setTimeout(() => {
            if (baseImg) baseImg.src = waveOnePawSrc;
          }, 980)
        );
        petTimer = setTimeout(() => {
          comp.classList.remove("is-petted");
          if (baseImg) baseImg.src = neutralSrc;
        }, 1260);
      }

      api.interactPet().catch(() => {});
    });

    container.querySelector("[data-open-shop]")?.addEventListener("click", () => openShopOrStorage("shop"));
    container.querySelector("[data-open-storage]")?.addEventListener("click", () => openShopOrStorage("storage"));
  }

  function openShopOrStorage(mode) {
    const modal = document.getElementById("modal-root");
    if (!modal) return;
    let firstDraw = true;
    document.body.classList.add("has-sheet-open");

    function closeModalSmooth() {
      document.body.classList.remove("has-sheet-open");
      modal.classList.add("is-closing");
      setTimeout(() => {
        modal.classList.add("hidden");
        modal.classList.remove("is-closing");
        modal.innerHTML = "";
      }, 200);
    }

    function wireAppleSheetDrag(sheetEl) {
      if (!sheetEl) return;
      const handle = sheetEl.querySelector(".modal-handle");
      if (!handle) return;
      let startY = 0;
      let dy = 0;
      let active = false;
      handle.style.cursor = "grab";
      handle.addEventListener("pointerdown", (e) => {
        active = true;
        startY = e.clientY;
        dy = 0;
        sheetEl.style.transition = "none";
        handle.setPointerCapture?.(e.pointerId);
      });
      handle.addEventListener("pointermove", (e) => {
        if (!active) return;
        dy = e.clientY - startY;
        // Apple rubber-banding upward, 1:1 follow downward!
        const offset = dy < 0 ? (dy * 120 * 0.25) / (120 + 0.25 * Math.abs(dy)) : dy;
        sheetEl.style.transform = `translate3d(0, ${offset}px, 0)`;
      });
      handle.addEventListener("pointerup", () => {
        if (!active) return;
        active = false;
        if (dy > 80) {
          closeModalSmooth();
        } else {
          sheetEl.style.transition = "transform 300ms cubic-bezier(0.22, 1, 0.36, 1)";
          sheetEl.style.transform = "translate3d(0, 0, 0)";
        }
      });
    }

    function drawSheet() {
      const items = mode === "shop" ? data.shop || [] : data.storage || [];
      const prevScroll = modal.querySelector(".modal-sheet")?.scrollTop || 0;
      modal.classList.remove("hidden", "is-closing");
      modal.innerHTML = `
        <div class="modal-sheet ${firstDraw ? "" : "is-settled"}">
          <div class="modal-handle"></div>
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
            <h2 style="font-size:21px">${mode === "shop" ? t("pet_shop") : t("pet_storage")}</h2>
            <div class="oranges-pill tabular">
              <img src="/assets/pet/items/orange_currency.png" data-orange-icon alt="" style="width:16px;height:16px" />
              <span>${data.oranges_balance}</span>
            </div>
          </div>
          ${
            !items.length
              ? `<p class="flow-sub" style="text-align:center;padding:24px 0">${t("pet_empty_storage")}</p>`
              : `<div class="shop-grid">
                  ${items
                    .map((it) => {
                      const isPreview = previewItem?.id === it.id;
                      const actionBtn =
                        mode === "shop"
                          ? it.owned
                            ? `<button type="button" class="btn btn-secondary" style="min-height:36px;width:100%;font-size:13px" disabled>${t("pet_owned")}</button>`
                            : `<button type="button" class="btn btn-primary" style="min-height:36px;width:100%;font-size:13px" data-buy-item="${it.id}" ${data.oranges_balance < it.price ? "disabled" : ""}>${t("pet_buy")} · ${it.price} 🍊</button>`
                          : `<button type="button" class="btn ${it.equipped ? "btn-secondary" : "btn-primary"}" style="min-height:36px;width:100%;font-size:13px" data-toggle-equip="${it.id}" data-equipped="${it.equipped ? "1" : "0"}">${
                              it.equipped
                                ? it.type === "toy"
                                  ? t("pet_remove_toy")
                                  : t("pet_unequip")
                                : it.type === "toy"
                                ? t("pet_place_toy")
                                : t("pet_equip")
                            }</button>`;

                      return `
                        <div class="shop-item-card ${isPreview ? "is-previewing" : ""}">
                          <img class="shop-item-img" src="${it.image}" alt="${escapeHtml(it.name)}" data-item-fallback="${it.id}" />
                          <div style="font-size:13.5px;font-weight:500">${escapeHtml(it.name)}</div>
                          <div style="font-size:11.5px;color:var(--text-secondary);min-height:30px">${escapeHtml(it.description)}</div>
                          ${
                            mode === "shop" && !it.owned
                              ? `<button type="button" class="btn-ghost" style="min-height:28px;font-size:12px;color:var(--brand-primary)" data-try-item="${it.id}">👁 ${t("pet_previewing").replace(":", "")}</button>`
                              : ""
                          }
                          ${actionBtn}
                        </div>`;
                    })
                    .join("")}
                </div>`
          }
        </div>
      `;

      firstDraw = false;
      const sheetEl = modal.querySelector(".modal-sheet");
      if (sheetEl && prevScroll > 0) sheetEl.scrollTop = prevScroll;
      wireAppleSheetDrag(sheetEl);

      modal.querySelectorAll("[data-orange-icon]").forEach((el) => attachSafeImgFallback(el, "orange", "orange"));
      modal.querySelectorAll("[data-item-fallback]").forEach((el) => attachSafeImgFallback(el, "topic", el.dataset.itemFallback));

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
            showToast({ title: "Shop", subtitle: err.message });
          }
        })
      );

      modal.querySelectorAll("[data-toggle-equip]").forEach((btn) =>
        btn.addEventListener("click", async () => {
          haptic("selection");
          const equip = btn.dataset.equipped !== "1";
          try {
            data = await api.equipItem(btn.dataset.toggleEquip, equip);
            render();
            drawSheet();
          } catch (err) {
            showToast({ title: "Storage", subtitle: err.message });
          }
        })
      );
    }

    drawSheet();
  }

  render();
  return () => {};
}

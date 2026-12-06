import { api, haptic } from "../api.js?v=1796548398";
import { attachSafeImgFallback, phIcon } from "../icons.js?v=1796548398";
import { escapeHtml, showToast } from "../vfx.js?v=1796548398";

/**
 * Profile & Settings Screen:
 * - Top-left circular Telegram avatar + username (or display name) + permanent 7-digit Scrollify ID
 * - 8 Custom Illustrated Achievements (unlocked vs locked states + progress bars)
 * - Compact Apple Health-style Learning Statistics
 * - Native iOS Grouped Settings (Light/Dark theme, RU/EN switch preserving separate progresses,
 *   Subscription status, TTS toggle, Reduced Motion toggle, Retake Diagnostic, Account Deletion)
 */
export async function renderProfileScreen({
  container,
  state,
  t,
  signal = undefined,
  isStale = null,
  preserveScroll = false,
  onSettingsChanged,
  onOpenPaywall,
  onRetakeDiagnostic,
  onAccountDeleted,
}) {
  const prevScroll = preserveScroll ? container.querySelector(".scroll-screen")?.scrollTop || 0 : 0;
  const data = await api.getProfile({ signal });
  if (isStale?.()) return () => {};
  const u = data.user;
  const stats = data.stats;
  const limits = data.limits;
  const achievements = data.achievements || [];

  const initials = (u.first_name || u.display_name || "S").slice(0, 1).toUpperCase();
  const subDate = limits.expires_at ? new Date(limits.expires_at).toLocaleDateString() : "";
  const unlockedCount = achievements.filter((a) => a.unlocked).length;

  // Show top 2 featured achievements on Profile (unlocked or closest to unlocking first)
  const previewAchievements = [...achievements]
    .sort((a, b) => {
      if (a.unlocked !== b.unlocked) return a.unlocked ? -1 : 1;
      const pa = a.progress / Math.max(1, a.target);
      const pb = b.progress / Math.max(1, b.target);
      return pb - pa;
    })
    .slice(0, 2);

  function renderAchCard(a) {
    const pct = Math.min(100, Math.round((a.progress / Math.max(1, a.target)) * 100));
    return `
      <div class="ach-card ${a.unlocked ? "is-unlocked" : "is-locked"}">
        <img class="ach-img" src="${a.image}" alt="${escapeHtml(a.title)}" data-ach-img />
        <div class="ach-title">${escapeHtml(a.title)}</div>
        <div class="ach-desc">${escapeHtml(a.description)}</div>
        <div class="ach-bar-track"><div class="ach-bar-fill" style="width:${pct}%"></div></div>
        <div class="tabular" style="font-size:11px;color:var(--text-tertiary)">${a.progress}/${a.target}</div>
      </div>`;
  }

  container.innerHTML = `
    <div class="scroll-screen ${preserveScroll ? "" : "screen-enter"}">
      <!-- Top Hero: Circular Avatar Left + Username & 7-digit Scrollify ID Right -->
      <div class="profile-hero">
        <div class="profile-avatar">
          ${u.avatar_url ? `<img src="${escapeHtml(u.avatar_url)}" alt="" />` : `<span>${escapeHtml(initials)}</span>`}
        </div>
        <div style="min-width:0;flex:1">
          <div class="profile-name">${escapeHtml(u.display_name)}</div>
          <div class="profile-id-pill tabular">ID ${escapeHtml(u.scrollify_id)}</div>
        </div>
      </div>

      <!-- Featured Achievements (2 items + "See more" dedicated menu button) -->
      <div style="display:flex;align-items:center;justify-content:space-between;margin:18px 0 10px">
        <h2 class="section-heading" style="margin:0">${t("profile_achievements")}</h2>
        <span class="tabular" style="font-size:13px;color:var(--text-secondary)">${unlockedCount}/${achievements.length}</span>
      </div>
      <div class="ach-grid">
        ${previewAchievements.map(renderAchCard).join("")}
      </div>
      <button type="button" class="btn btn-secondary btn-full" style="margin-top:10px;min-height:44px;gap:6px" data-open-all-ach>
        <span>${t("profile_see_more_ach")} (${achievements.length})</span>
        ${phIcon("caretRight")}
      </button>

      <!-- Learning Statistics -->
      <h2 class="section-heading">${t("profile_stats")}</h2>
      <div class="stats-grid">
        <div class="stat-tile">
          <div class="stat-value">${escapeHtml(u.cefr_label)}</div>
          <div class="stat-label">${t("stat_level")} · ${escapeHtml(u.level_label)}</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value tabular">${stats.mastered_words}</div>
          <div class="stat-label">${t("stat_words")}</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value tabular">${stats.total_correct_answers}</div>
          <div class="stat-label">${t("stat_correct")}</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value tabular">${stats.completed_topics}</div>
          <div class="stat-label">${t("stat_topics")}</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value tabular">${stats.completed_lessons || 0}</div>
          <div class="stat-label">${u.ui_language === "ru" ? "Пройдено уроков" : "Lessons done"}</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value tabular">${stats.due_reviews || 0}</div>
          <div class="stat-label">${u.ui_language === "ru" ? "На повторении" : "Due for review"}</div>
        </div>
      </div>

      <!-- Native iOS Grouped Settings -->
      <h2 class="section-heading">${t("settings_title")}</h2>
      <div class="settings-group">
        <div class="settings-row">
          <div class="settings-row-title">${t("set_theme")}</div>
          <div class="seg-control">
            <button type="button" class="seg-btn ${u.theme === "light" ? "is-active" : ""}" data-set-theme="light">${t("set_theme_light")}</button>
            <button type="button" class="seg-btn ${u.theme === "dark" ? "is-active" : ""}" data-set-theme="dark">${t("set_theme_dark")}</button>
          </div>
        </div>

        <div class="settings-row">
          <div>
            <div class="settings-row-title">${t("set_lang")}</div>
            <div class="settings-row-sub">${t("set_lang_sub")}</div>
          </div>
          <div class="seg-control">
            <button type="button" class="seg-btn ${u.ui_language === "ru" ? "is-active" : ""}" data-set-lang="ru">RU</button>
            <button type="button" class="seg-btn ${u.ui_language === "en" ? "is-active" : ""}" data-set-lang="en">EN</button>
          </div>
        </div>

        <button type="button" class="settings-row" data-sub-row>
          <div>
            <div class="settings-row-title">${t("set_sub")}</div>
            <div class="settings-row-sub">${
              limits.is_premium ? `${t("set_sub_active")} ${subDate}` : t("set_sub_free")
            }</div>
          </div>
          <span style="color:var(--brand-primary);font-size:13px;font-weight:500;display:inline-flex;align-items:center;gap:4px">${
            limits.is_premium
              ? "Premium"
              : `<span>50</span>${phIcon("starFill")}${phIcon("caretRight")}`
          }</span>
        </button>

        <div class="settings-row">
          <div class="settings-row-title">${t("set_tts")}</div>
          <button type="button" class="ios-switch ${u.tts_enabled ? "is-on" : ""}" data-toggle-tts aria-pressed="${u.tts_enabled}"></button>
        </div>

        <div class="settings-row">
          <div class="settings-row-title">${t("set_motion")}</div>
          <button type="button" class="ios-switch ${u.reduced_motion ? "is-on" : ""}" data-toggle-motion aria-pressed="${u.reduced_motion}"></button>
        </div>

        <button type="button" class="settings-row" data-retake-diag>
          <div class="settings-row-title">${t("set_retake_diag")}</div>
          <span style="color:var(--text-tertiary);display:inline-flex">${phIcon("caretRight")}</span>
        </button>

        ${
          u.is_admin
            ? `<button type="button" class="settings-row adm-entry-row" data-open-admin>
                 <div>
                   <div class="settings-row-title" style="color:var(--brand-primary);font-weight:600;display:inline-flex;align-items:center;gap:6px">${phIcon("shieldCheckFill")}<span>${t("admin_btn")}</span></div>
                   <div class="settings-row-sub">${t("admin_btn_sub")}</div>
                 </div>
                 <span style="color:var(--brand-primary);display:inline-flex">${phIcon("caretRight")}</span>
               </button>`
            : ""
        }

        <button type="button" class="settings-row" data-delete-account>
          <div class="settings-row-title" style="color:var(--error)">${t("set_delete_acc")}</div>
          <span style="color:var(--error);display:inline-flex">${phIcon("caretRight")}</span>
        </button>
      </div>
    </div>
  `;

  if (preserveScroll && prevScroll > 0) {
    const sc = container.querySelector(".scroll-screen");
    if (sc) sc.scrollTop = prevScroll;
  }

  container.querySelectorAll("[data-ach-img]").forEach((el) => attachSafeImgFallback(el, "badge", "badge"));

  // Open dedicated Achievements menu (all 8 illustrated achievements)
  container.querySelector("[data-open-all-ach]")?.addEventListener("click", () => {
    haptic("light");
    const flowRoot = document.getElementById("flow-root");
    if (!flowRoot) return;
    flowRoot.classList.remove("hidden", "is-closing");
    flowRoot.innerHTML = `
      <div class="flow-frame">
        <div class="flow-topbar" style="justify-content:space-between;margin-bottom:14px">
          <button type="button" class="btn-ghost" style="display:inline-flex;align-items:center;gap:6px" data-close-ach-menu>${phIcon("arrowLeft")}<span>${t("btn_back")}</span></button>
          <span class="tabular" style="font-size:13px;color:var(--text-secondary)">${unlockedCount}/${achievements.length}</span>
        </div>
        <h1 class="flow-heading" style="margin-bottom:14px">${t("profile_all_ach")}</h1>
        <div class="ach-grid" style="padding-bottom:24px">
          ${achievements.map(renderAchCard).join("")}
        </div>
      </div>
    `;
    flowRoot.querySelectorAll("[data-ach-img]").forEach((el) => attachSafeImgFallback(el, "badge", "badge"));
    flowRoot.querySelector("[data-close-ach-menu]")?.addEventListener("click", () => {
      haptic("light");
      flowRoot.classList.add("is-closing");
      setTimeout(() => {
        flowRoot.classList.add("hidden");
        flowRoot.classList.remove("is-closing");
        flowRoot.innerHTML = "";
      }, 180);
    });
  });

  container.querySelectorAll("[data-set-theme]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const nextTheme = btn.dataset.setTheme;
      if (u.theme === nextTheme) return;
      haptic("selection");
      u.theme = nextTheme;
      // Instant zero-jerk in-place segmented highlight + smooth CSS cross-fade (no DOM rebuild or scroll jump!)
      container.querySelectorAll("[data-set-theme]").forEach((b) => {
        b.classList.toggle("is-active", b.dataset.setTheme === nextTheme);
      });
      onSettingsChanged?.({ theme: nextTheme, inPlace: true });
      api.updateSettings({ theme: nextTheme }).catch(() => {});
    })
  );

  container.querySelectorAll("[data-set-lang]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const nextLang = btn.dataset.setLang;
      if (u.ui_language === nextLang) return;
      haptic("selection");
      // Immediate segmented highlight + soft crossfade (no jump to top!)
      container.querySelectorAll("[data-set-lang]").forEach((b) => {
        b.classList.toggle("is-active", b.dataset.setLang === nextLang);
      });
      await api.updateSettings({ ui_language: nextLang });
      onSettingsChanged?.({ ui_language: nextLang, preserveScroll: true });
    })
  );

  container.querySelector("[data-sub-row]")?.addEventListener("click", () => {
    haptic("light");
    if (!limits.is_premium) {
      onOpenPaywall?.();
    } else if (state.bootstrap.allow_test_stars_purchase) {
      openSubscriptionInfoSheet(limits, t, onSettingsChanged);
    } else {
      showToast({ title: "Scrollify Premium", subtitle: `${t("set_sub_active")} ${subDate}` });
    }
  });

  container.querySelector("[data-toggle-tts]")?.addEventListener("click", (e) => {
    haptic("selection");
    u.tts_enabled = !u.tts_enabled;
    e.currentTarget.classList.toggle("is-on", u.tts_enabled);
    e.currentTarget.setAttribute("aria-pressed", String(u.tts_enabled));
    onSettingsChanged?.({ tts_enabled: u.tts_enabled, inPlace: true });
    api.updateSettings({ tts_enabled: u.tts_enabled }).catch(() => {});
  });

  container.querySelector("[data-toggle-motion]")?.addEventListener("click", (e) => {
    haptic("selection");
    u.reduced_motion = !u.reduced_motion;
    e.currentTarget.classList.toggle("is-on", u.reduced_motion);
    e.currentTarget.setAttribute("aria-pressed", String(u.reduced_motion));
    onSettingsChanged?.({ reduced_motion: u.reduced_motion, inPlace: true });
    api.updateSettings({ reduced_motion: u.reduced_motion }).catch(() => {});
  });

  container.querySelector("[data-retake-diag]")?.addEventListener("click", async () => {
    haptic("light");
    await api.retakeDiagnostic();
    onRetakeDiagnostic?.();
  });

  if (u.is_admin) {
    container.querySelector("[data-open-admin]")?.addEventListener("click", async () => {
      haptic("medium");
      const { openAdminPanel } = await import("./admin.js?v=1796548398");
      openAdminPanel({
        onClose: () => {
          onSettingsChanged?.({});
        },
      });
    });
  }

  container.querySelector("[data-delete-account]")?.addEventListener("click", () => {
    haptic("warning");
    openDeleteConfirmModal(t, async () => {
      await api.deleteAccount();
      onAccountDeleted?.();
    });
  });

  return () => {};
}

function openSubscriptionInfoSheet(limits, t, onChanged) {
  const modal = document.getElementById("modal-root");
  if (!modal) return;
  modal.classList.remove("hidden");
  modal.innerHTML = `
    <div class="modal-sheet">
      <div class="modal-handle"></div>
      <h2 style="font-size:20px;margin-bottom:8px">Scrollify Premium</h2>
      <p class="flow-sub">${t("pw_terms")}</p>
      <div style="display:flex;flex-direction:column;gap:10px">
        <button type="button" class="btn btn-secondary btn-full" data-expire-sandbox>Simulate Expiry (Sandbox Test)</button>
        <button type="button" class="btn btn-primary btn-full" data-close-sub>${t("btn_close")}</button>
      </div>
    </div>
  `;
  const close = () => {
    modal.classList.add("hidden");
    modal.innerHTML = "";
  };
  modal.onclick = (e) => {
    if (e.target === modal) close();
  };
  modal.querySelector("[data-close-sub]")?.addEventListener("click", close);
  modal.querySelector("[data-expire-sandbox]")?.addEventListener("click", async () => {
    await api.sandboxSubscription("expire");
    close();
    onChanged?.({ subscription: "expired" });
  });
}

function openDeleteConfirmModal(t, onConfirm) {
  const modal = document.getElementById("modal-root");
  if (!modal) return;
  modal.classList.remove("hidden");
  modal.innerHTML = `
    <div class="modal-sheet">
      <div class="modal-handle"></div>
      <h2 style="font-size:20px;margin-bottom:8px;color:var(--error)">${t("set_delete_acc")}</h2>
      <p class="flow-sub">${t("set_delete_confirm")}</p>
      <div style="display:flex;flex-direction:column;gap:10px">
        <button type="button" class="btn btn-danger btn-full" data-confirm-del>${t("set_delete_acc")}</button>
        <button type="button" class="btn btn-secondary btn-full" data-cancel-del>${t("btn_close")}</button>
      </div>
    </div>
  `;
  const close = () => {
    modal.classList.add("hidden");
    modal.innerHTML = "";
  };
  modal.onclick = (e) => {
    if (e.target === modal) close();
  };
  modal.querySelector("[data-cancel-del]")?.addEventListener("click", close);
  modal.querySelector("[data-confirm-del]")?.addEventListener("click", async () => {
    close();
    await onConfirm();
  });
}

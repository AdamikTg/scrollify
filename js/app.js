import { api, haptic, initTelegramWebApp, syncTelegramChrome } from "./api.js";
import { runGiftRevealFlow } from "./giftModal.js";
import { createTranslator } from "./i18n.js";
import { hydrateTabIcons } from "./icons.js";
import { renderFeedScreen } from "./screens/feed.js";
import { renderMaterialsScreen } from "./screens/materials.js";
import {
  runDiagnosticFlow,
  runMoodCheckinFlow,
  runOnboardingFlow,
  runPaywallFlow,
} from "./screens/onboarding.js";
import { renderPetScreen } from "./screens/pet.js";
import { renderProfileScreen } from "./screens/profile.js";
import { renderSavedScreen } from "./screens/saved.js";
import { clearVFX, showSadErrorState } from "./vfx.js";

const state = {
  bootstrap: null,
  activeTab: "feed",
  cleanupScreen: null,
};

function applyThemeAndPrefs(user) {
  const theme = user.theme === "dark" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", theme);
  document.documentElement.setAttribute("lang", user.ui_language || "ru");
  document.documentElement.classList.toggle("reduced-motion", Boolean(user.reduced_motion));
  syncTelegramChrome(theme);
  applyNavLabels(user.ui_language || "ru");
}

function applyNavLabels(lang) {
  const t = createTranslator(lang);
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
}

function hideSplash() {
  const splash = document.getElementById("splash-screen");
  if (!splash) return;
  splash.classList.add("is-leaving");
  setTimeout(() => splash.remove(), 440);
}

function preloadCoreAssets() {
  const urls = [
    "./assets/nav/tab_feed.png",
    "./assets/nav/tab_materials.png",
    "./assets/nav/tab_pet.png",
    "./assets/nav/tab_saved.png",
    "./assets/nav/tab_profile.png",
    "./assets/pet/ui/shop_icon.png",
    "./assets/pet/ui/storage_icon.png",
    "./assets/pet/items/orange_currency.png",
    "./assets/mascot/capybara_master.png",
    "./assets/cards/happy_family.png",
    "./assets/cards/friends_cafe.png",
    "./assets/cards/glasses_book.png",
    "./assets/cards/alarm_clock.png",
    "./assets/cards/apple_coffee.png",
    "./assets/cards/passport_plane.png",
  ];
  return Promise.all(
    urls.map(
      (src) =>
        new Promise((resolve) => {
          const img = new Image();
          img.onload = () => resolve();
          img.onerror = () => resolve();
          img.src = src;
        })
    )
  );
}

async function refreshBootstrap() {
  state.bootstrap = await api.bootstrap();
  applyThemeAndPrefs(state.bootstrap.user);
  return state.bootstrap;
}

function moveTabSlider(tab, instant = false) {
  const slider = document.getElementById("muse-tab-slider");
  const activeBtn = document.querySelector(`.muse-tab[data-tab="${tab}"]`);
  if (!slider || !activeBtn) return;
  if (instant) slider.classList.add("is-instant");
  const left = activeBtn.offsetLeft;
  const width = activeBtn.offsetWidth;
  if (width > 0) {
    slider.style.width = `${width}px`;
    slider.style.transform = `translate3d(${left}px, 0, 0)`;
  }
  if (instant) {
    void slider.offsetWidth;
    slider.classList.remove("is-instant");
  }
}

function enterMainShell() {
  document.getElementById("flow-root")?.classList.add("hidden");
  document.getElementById("app-shell")?.classList.remove("hidden");
  switchTab(state.activeTab, true);
  requestAnimationFrame(() => moveTabSlider(state.activeTab, true));
}

function openPaywallOverlay() {
  runPaywallFlow({
    state,
    onClose: async () => {
      await refreshBootstrap();
      document.getElementById("flow-root")?.classList.add("hidden");
      if (state.bootstrap.limits.needs_mood_checkin && state.bootstrap.user.onboarding_completed) {
        runMoodCheckinFlow({
          state,
          onDone: async () => {
            await refreshBootstrap();
            enterMainShell();
          },
        });
      } else {
        enterMainShell();
      }
    },
  });
}

async function openSubfeed({ topicId = null, customCards = null, label }) {
  const flowRoot = document.getElementById("flow-root");
  flowRoot.classList.remove("hidden", "is-closing");
  const t = createTranslator(state.bootstrap.user.ui_language);
  let cleanupSub = null;
  cleanupSub = await renderFeedScreen({
    container: flowRoot,
    state,
    t,
    topicId,
    customCards,
    headerLabel: label,
    onCloseSubfeed: () => {
      cleanupSub?.();
      flowRoot.classList.add("is-closing");
      setTimeout(() => {
        flowRoot.classList.add("hidden");
        flowRoot.classList.remove("is-closing");
        flowRoot.innerHTML = "";
        switchTab(state.activeTab, true, { preserveScroll: true });
      }, 180);
    },
    onOpenPaywall: openPaywallOverlay,
    onLimitsUpdated: (limits) => {
      state.bootstrap.limits = limits;
    },
  });
}

async function switchTab(tab, force = false, opts = {}) {
  if (!force && state.activeTab === tab) return;
  state.activeTab = tab;
  clearVFX();

  document.querySelectorAll(".muse-tab").forEach((btn) => {
    const active = btn.dataset.tab === tab;
    btn.classList.toggle("is-active", active);
    if (active) btn.setAttribute("aria-current", "page");
    else btn.removeAttribute("aria-current");
  });
  moveTabSlider(tab, force);

  if (state.cleanupScreen) {
    state.cleanupScreen();
    state.cleanupScreen = null;
  }

  const root = document.getElementById("screen-root");
  const t = createTranslator(state.bootstrap.user.ui_language);
  root.classList.add("is-switching");

  try {
    if (tab === "feed") {
      state.cleanupScreen = await renderFeedScreen({
        container: root,
        state,
        t,
        onOpenPaywall: openPaywallOverlay,
        onLimitsUpdated: (limits) => {
          state.bootstrap.limits = limits;
        },
      });
    } else if (tab === "materials") {
      state.cleanupScreen = await renderMaterialsScreen({
        container: root,
        state,
        t,
        onOpenTopic: (topicId, title) => openSubfeed({ topicId, label: title }),
      });
    } else if (tab === "pet") {
      state.cleanupScreen = await renderPetScreen({
        container: root,
        state,
        t,
        onOpenPaywall: openPaywallOverlay,
      });
    } else if (tab === "saved") {
      state.cleanupScreen = await renderSavedScreen({
        container: root,
        t,
        onOpenSavedGroup: (grp) =>
          openSubfeed({ customCards: grp.cards, label: grp.title }),
        onGoFeed: () => switchTab("feed"),
      });
    } else if (tab === "profile") {
      state.cleanupScreen = await renderProfileScreen({
        container: root,
        state,
        t,
        preserveScroll: Boolean(opts.preserveScroll),
        onSettingsChanged: async (patch = {}) => {
          if (patch.inPlace) {
            if (patch.theme) {
              state.bootstrap.user.theme = patch.theme;
              document.documentElement.classList.add("theme-transitioning");
              applyThemeAndPrefs(state.bootstrap.user);
              setTimeout(() => document.documentElement.classList.remove("theme-transitioning"), 300);
            }
            if (patch.tts_enabled !== undefined) {
              state.bootstrap.user.tts_enabled = patch.tts_enabled;
            }
            if (patch.reduced_motion !== undefined) {
              state.bootstrap.user.reduced_motion = patch.reduced_motion;
              applyThemeAndPrefs(state.bootstrap.user);
            }
            return;
          }
          await refreshBootstrap();
          switchTab("profile", true, { preserveScroll: Boolean(patch.preserveScroll) });
        },
        onOpenPaywall: openPaywallOverlay,
        onRetakeDiagnostic: () => {
          runDiagnosticFlow({
            state,
            onFinish: async () => {
              await refreshBootstrap();
              enterMainShell();
            },
          });
        },
        onAccountDeleted: async () => {
          window.location.reload();
        },
      });
    }
  } catch (err) {
    showSadErrorState({
      container: root,
      title: t("error_title"),
      message: err?.message || "",
      retryLabel: t("error_retry"),
      onRetry: () => switchTab(tab, true),
    });
  } finally {
    requestAnimationFrame(() => root.classList.remove("is-switching"));
  }
}

async function boot() {
  initTelegramWebApp();
  hydrateTabIcons();

  // Wire Muse floating tab bar clicks
  document.querySelectorAll(".muse-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      haptic("selection");
      switchTab(btn.dataset.tab);
    });
  });

  // Keep sliding tab pill aligned on viewport resize / orientation change
  window.addEventListener("resize", () => moveTabSlider(state.activeTab, true));

  document.getElementById("offline-retry-btn")?.addEventListener("click", () => {
    window.location.reload();
  });

  const splashPacing = new Promise((resolve) => setTimeout(resolve, 2450));
  const preloadPromise = Promise.race([
    preloadCoreAssets(),
    new Promise((resolve) => setTimeout(resolve, 2450)),
  ]);
  await Promise.all([refreshBootstrap(), preloadPromise, splashPacing]);
  requestAnimationFrame(() => hideSplash());

  const u = state.bootstrap.user;
  const limits = state.bootstrap.limits;

  async function continuePostGift() {
    const curUser = state.bootstrap.user;
    const curLimits = state.bootstrap.limits;

    // Step 1: First-run Onboarding Survey -> Diagnostic -> Paywall -> Mood -> Main Feed
    if (!curUser.onboarding_completed) {
      runOnboardingFlow({
        state,
        onComplete: async (updated) => {
          state.bootstrap = updated;
          applyThemeAndPrefs(state.bootstrap.user);
          runDiagnosticFlow({
            state,
            onFinish: async () => {
              await refreshBootstrap();
              if (state.bootstrap.limits.is_premium || state.bootstrap.user.paywall_seen) {
                enterMainShell();
              } else {
                openPaywallOverlay();
              }
            },
          });
        },
      });
      return;
    }

    // Step 2: Diagnostic pending (e.g. retaken)
    if (!curUser.diagnostic_completed) {
      runDiagnosticFlow({
        state,
        onFinish: async () => {
          await refreshBootstrap();
          if (!state.bootstrap.user.paywall_seen && !state.bootstrap.limits.is_premium) {
            openPaywallOverlay();
          } else {
            enterMainShell();
          }
        },
      });
      return;
    }

    // Step 3: Post-diagnostic Paywall (first time only)
    if (!curUser.paywall_seen && !curLimits.is_premium) {
      openPaywallOverlay();
      return;
    }

    // Step 4: Daily Mood Check-in (once per day after 00:00 local time)
    if (curLimits.needs_mood_checkin) {
      runMoodCheckinFlow({
        state,
        onDone: async () => {
          await refreshBootstrap();
          enterMainShell();
        },
      });
      return;
    }

    // Step 5: Main App Shell
    enterMainShell();
  }

  // Show full-screen Gift Unboxing animation immediately upon opening if an unclaimed gift awaits!
  if (state.bootstrap.pending_gift) {
    runGiftRevealFlow({
      gift: state.bootstrap.pending_gift,
      onClaimed: async () => {
        await refreshBootstrap();
        await continuePostGift();
      },
    });
    return;
  }

  await continuePostGift();
}

boot().catch((err) => {
  console.error("Scrollify boot failed:", err);
  hideSplash();
  const flowRoot = document.getElementById("flow-root");
  if (flowRoot) {
    flowRoot.classList.remove("hidden");
    const isAuthGate = err?.status === 401 && !window.Telegram?.WebApp?.initData;
    if (isAuthGate) {
      flowRoot.innerHTML = `
        <div class="empty-state-box">
          <img src="./assets/mascot/capybara_paywall.png" alt="Scrollify" />
          <h2 class="flow-heading" style="font-size:21px;margin:2px 0">Открой в Telegram</h2>
          <p class="flow-sub" style="max-width:300px;margin:0">
            Scrollify работает как Telegram Mini App. Нажми кнопку ниже, чтобы запустить обучение с капибарой!
          </p>
          <a href="https://t.me/Scrollifybot" class="btn btn-primary" style="margin-top:10px;text-decoration:none">
            Открыть @Scrollifybot
          </a>
        </div>`;
    } else {
      showSadErrorState({
        container: flowRoot,
        title: "Не удалось загрузить Scrollify",
        message: err?.message || "Проверьте соединение и попробуйте снова.",
        retryLabel: "Повторить",
        onRetry: () => window.location.reload(),
      });
    }
  }
});

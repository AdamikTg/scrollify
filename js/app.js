import { api, haptic, initTelegramWebApp, syncTelegramChrome } from "./api.js?v=1796656338";
import { createTranslator } from "./i18n.js?v=1796656338";
import { hydrateTabIcons } from "./icons.js?v=1796656338";
import { renderFeedScreen } from "./screens/feed.js?v=1796656338";
import { clearVFX, showSadErrorState } from "./vfx.js?v=1796656338";

// Lazy code-split loaders for non-initial screens & overlays (keeps initial Mini App startup ultra-light!)
const loadGiftModal = () => import("./giftModal.js?v=1796656338");
const loadLessonPlayer = () => import("./screens/lessonPlayer.js?v=1796656338");
const loadMaterialsScreen = () => import("./screens/materials.js?v=1796656338");
const loadOnboarding = () => import("./screens/onboarding.js?v=1796656338");
const loadPetScreen = () => import("./screens/pet.js?v=1796656338");
const loadProfileScreen = () => import("./screens/profile.js?v=1796656338");
const loadSavedScreen = () => import("./screens/saved.js?v=1796656338");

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

let splashDraining = false;

function hideSplash() {
  const splash = document.getElementById("splash-screen");
  if (!splash || splashDraining) return Promise.resolve();
  splashDraining = true;

  const svg = document.getElementById("splash-liquid-svg");
  const pathEl = document.getElementById("splash-liquid-path");
  const contentLayer = document.getElementById("splash-content-layer");
  const innerEl = document.getElementById("splash-inner");
  const wordmarkEl = document.getElementById("splash-wordmark");

  const reducedMotion =
    document.documentElement.classList.contains("reduced-motion") ||
    window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;

  if (!svg || !pathEl || !contentLayer || reducedMotion) {
    splash.classList.add("is-draining");
    splash.style.transition = "transform 380ms cubic-bezier(0.22, 1, 0.36, 1)";
    splash.style.transform = "translate3d(0, 100%, 0)";
    return new Promise((resolve) => {
      setTimeout(() => {
        splash.remove();
        resolve();
      }, 400);
    });
  }

  const W = Math.max(320, window.innerWidth || 390);
  const H = Math.max(480, window.innerHeight || 844);

  // Measure live resting geometry before switching into draining transform control
  const mascotRect = innerEl?.getBoundingClientRect() || { top: H * 0.36, height: 184 };
  const wmRect = wordmarkEl?.getBoundingClientRect() || { top: H * 0.90, height: 40 };

  // Update path to full-viewport coordinates synchronously in the exact same tick as viewBox
  // so there is NEVER a 1-frame flash when transitioning from 0..100 viewBox to 0..W x 0..H!
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  pathEl.setAttribute("d", `M 0 -56 L ${W} -56 L ${W} ${H + 260} L 0 ${H + 260} Z`);
  splash.classList.add("is-draining");

  // Smooth C1 pickup ramp: zero velocity jump when the moving liquid wave catches an element
  const softRamp = (d, k) => {
    if (d <= 0) return 0;
    if (d >= k) return d - k * 0.5;
    return (d * d) / (2 * k);
  };

  // Velvety gravity-assisted drain curve: smooth surface-tension start, steady organic flow, clean exit
  const easeLiquid = (t) => {
    const x = t < 0 ? 0 : t > 1 ? 1 : t;
    const sine = 0.5 - 0.5 * Math.cos(Math.PI * x);
    const grav = Math.pow(x, 1.55);
    return sine * 0.62 + grav * 0.38;
  };

  const DURATION_MS = 860;
  const startY = -56;
  const endY = H + 240;
  const mascotPickupY = mascotRect.top - 44;
  const wmPickupY = wmRect.top - 58;
  const SEGMENTS = 24;
  const startTs = performance.now();

  return new Promise((resolve) => {
    function renderDrainFrame(now) {
      const elapsed = Math.max(0, now - startTs);
      const t = Math.min(1, elapsed / DURATION_MS);
      const p = easeLiquid(t);
      const waterY = startY + (endY - startY) * p;

      // Soft, stylized organic wave amplitude swells smoothly mid-drain and relaxes cleanly
      const env = Math.sin(Math.min(1, t * 1.08) * Math.PI);
      const amp1 = 26 * (0.28 + 0.72 * env);
      const amp2 = 9 * (0.22 + 0.78 * env);
      const phase1 = t * Math.PI * 2.25 + 0.4;
      const phase2 = t * Math.PI * 3.55 - 0.8;

      const wavePts = [];
      for (let i = 0; i <= SEGMENTS; i++) {
        const u = i / SEGMENTS;
        const x = u * W;
        const y =
          waterY +
          amp1 * Math.sin(u * Math.PI * 1.95 + phase1) +
          amp2 * Math.sin(u * Math.PI * 3.85 - phase2);
        wavePts.push([x, y]);
      }

      // Build smooth quadratic SVG path for the draining solid #557DB5 liquid body
      let d = `M 0 ${wavePts[0][1].toFixed(1)}`;
      for (let i = 0; i < SEGMENTS; i++) {
        const [x0, y0] = wavePts[i];
        const [x1, y1] = wavePts[i + 1];
        const mx = ((x0 + x1) * 0.5).toFixed(1);
        const my = ((y0 + y1) * 0.5).toFixed(1);
        d += ` Q ${x0.toFixed(1)} ${y0.toFixed(1)} ${mx} ${my}`;
      }
      const lastPt = wavePts[SEGMENTS];
      d += ` L ${W} ${lastPt[1].toFixed(1)} L ${W} ${(H + 260).toFixed(0)} L 0 ${(H + 260).toFixed(0)} Z`;
      pathEl.setAttribute("d", d);

      // Sync clip-path on foreground layer so mascot & wordmark stay seamlessly inside the blue liquid
      const polyPts = wavePts.map(([x, y]) => `${x.toFixed(1)}px ${y.toFixed(1)}px`);
      polyPts.push(`${W}px ${H + 260}px`, `0px ${H + 260}px`);
      contentLayer.style.clipPath = `polygon(${polyPts.join(",")})`;

      // Compute gentle local wave slope at center for natural buoyant tilt as items ride the flow
      const midL = wavePts[Math.floor(SEGMENTS * 0.42)][1];
      const midR = wavePts[Math.ceil(SEGMENTS * 0.58)][1];
      const slopeDeg = Math.max(-5.5, Math.min(5.5, ((midR - midL) / (W * 0.16)) * 18));

      // 1. Wave reaches mascot -> scoops it smoothly downward with subtle buoyant tilt (zero opacity fade!)
      const mascotCarry = softRamp(waterY - mascotPickupY, 64) * 1.14;
      if (innerEl) {
        const carryFactor = Math.min(1, mascotCarry / 140);
        const mScale = 1 - 0.035 * carryFactor;
        const mRot = slopeDeg * 0.85 * carryFactor;
        innerEl.style.transform = `translate3d(0, ${(-22 + mascotCarry).toFixed(2)}px, 0) rotate(${mRot.toFixed(2)}deg) scale(${mScale.toFixed(4)})`;
      }

      // 2. Wave reaches "scrollify" wordmark -> sweeps it smoothly downward off-screen together with the liquid
      const wmCarry = softRamp(waterY - wmPickupY, 54) * 1.16;
      if (wordmarkEl) {
        const wmFactor = Math.min(1, wmCarry / 90);
        const wmRot = slopeDeg * 0.4 * wmFactor;
        wordmarkEl.style.transform = `translate3d(0, ${wmCarry.toFixed(2)}px, 0) rotate(${wmRot.toFixed(2)}deg)`;
      }

      if (t < 1) {
        requestAnimationFrame(renderDrainFrame);
      } else {
        splash.remove();
        resolve();
      }
    }

    // Paint frame 0 synchronously so there is zero 1-frame gap before the first rAF tick
    renderDrainFrame(startTs);
  });
}

async function refreshBootstrap(opts = {}) {
  state.bootstrap = await api.bootstrap(opts);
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

async function enterMainShell(initialFeedData = null) {
  document.getElementById("flow-root")?.classList.add("hidden");
  document.getElementById("app-shell")?.classList.remove("hidden");
  await switchTab(state.activeTab, true, { initialFeedData });
  requestAnimationFrame(() => moveTabSlider(state.activeTab, true));
}

async function openPaywallOverlay() {
  const { runPaywallFlow, runMoodCheckinFlow } = await loadOnboarding();
  runPaywallFlow({
    state,
    onClose: async () => {
      await refreshBootstrap();
      document.getElementById("flow-root")?.classList.add("hidden");
      if (state.bootstrap.limits.needs_mood_checkin && state.bootstrap.user.onboarding_completed) {
        runMoodCheckinFlow({
          state,
          onDone: async () => {
            await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
            enterMainShell(state.bootstrap.initial_feed || null);
          },
        });
      } else {
        enterMainShell();
      }
    },
  });
}

async function launchLesson(topicId, lessonId, restart = false) {
  const flowRoot = document.getElementById("flow-root");
  if (!flowRoot) return;
  const { openLessonPlayer } = await loadLessonPlayer();
  await openLessonPlayer({
    container: flowRoot,
    state,
    topicId,
    lessonId,
    restart,
    onExit: async (refreshNeeded) => {
      if (refreshNeeded) {
        await refreshBootstrap().catch(() => {});
      }
      switchTab(state.activeTab, true, { preserveScroll: true });
    },
    onStartNextLesson: (nextTopicId, nextLessonId, nextRestart = false) => {
      launchLesson(nextTopicId, nextLessonId, nextRestart);
    },
  });
}

async function launchPlacementTest(sectionId) {
  const flowRoot = document.getElementById("flow-root");
  if (!flowRoot) return;
  const { openSectionPlacementPlayer } = await loadLessonPlayer();
  await openSectionPlacementPlayer({
    container: flowRoot,
    state,
    sectionId,
    onExit: async (refreshNeeded) => {
      if (refreshNeeded) {
        await refreshBootstrap().catch(() => {});
      }
      switchTab(state.activeTab, true, { preserveScroll: true });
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

let tabSwitchSeq = 0;
let activeTabAbort = null;

async function switchTab(tab, force = false, opts = {}) {
  if (!force && state.activeTab === tab) return;
  const seq = ++tabSwitchSeq;
  const isStale = () => seq !== tabSwitchSeq;

  if (activeTabAbort) {
    activeTabAbort.abort();
  }
  activeTabAbort = new AbortController();
  const signal = activeTabAbort.signal;

  state.activeTab = tab;
  clearVFX();
  const toastRoot = document.getElementById("toast-root");
  if (toastRoot) toastRoot.innerHTML = "";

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
  if (!opts.preserveScroll) {
    root.innerHTML = "";
  }

  try {
    let cleanup = null;
    if (tab === "feed") {
      cleanup = await renderFeedScreen({
        container: root,
        state,
        t,
        signal,
        isStale,
        initialFeedData: opts.initialFeedData || null,
        onOpenPaywall: openPaywallOverlay,
        onLimitsUpdated: (limits) => {
          state.bootstrap.limits = limits;
        },
      });
    } else if (tab === "materials") {
      const { renderMaterialsScreen } = await loadMaterialsScreen();
      if (isStale()) return;
      cleanup = await renderMaterialsScreen({
        container: root,
        state,
        t,
        signal,
        isStale,
        onStartLesson: (topicId, lessonId, restart = false) => launchLesson(topicId, lessonId, restart),
        onStartPlacement: (sectionId) => launchPlacementTest(sectionId),
      });
    } else if (tab === "pet") {
      const { renderPetScreen } = await loadPetScreen();
      if (isStale()) return;
      cleanup = await renderPetScreen({
        container: root,
        state,
        t,
        signal,
        isStale,
        onOpenPaywall: openPaywallOverlay,
      });
    } else if (tab === "saved") {
      const { renderSavedScreen } = await loadSavedScreen();
      if (isStale()) return;
      cleanup = await renderSavedScreen({
        container: root,
        t,
        signal,
        isStale,
        onOpenSavedGroup: (grp) =>
          openSubfeed({ customCards: grp.cards, label: grp.title }),
        onGoFeed: () => switchTab("feed"),
      });
    } else if (tab === "profile") {
      const { renderProfileScreen } = await loadProfileScreen();
      if (isStale()) return;
      cleanup = await renderProfileScreen({
        container: root,
        state,
        t,
        signal,
        isStale,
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
        onRetakeDiagnostic: async () => {
          const { runDiagnosticFlow } = await loadOnboarding();
          runDiagnosticFlow({
            state,
            onFinish: async () => {
              await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
              enterMainShell(state.bootstrap.initial_feed || null);
            },
          });
        },
        onAccountDeleted: async () => {
          window.location.reload();
        },
      });
    }
    if (isStale()) {
      cleanup?.();
      return;
    }
    state.cleanupScreen = cleanup;
  } catch (err) {
    if (isStale() || err?.name === "AbortError") {
      return;
    }
    showSadErrorState({
      container: root,
      title: t("error_title"),
      message: err?.message || "",
      retryLabel: t("error_retry"),
      onRetry: () => switchTab(tab, true),
    });
  } finally {
    if (!isStale()) {
      requestAnimationFrame(() => root.classList.remove("is-switching"));
    }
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

  // Single combined startup request: bootstrap + first 12 feed cards (eliminates 2nd round trip!)
  await refreshBootstrap({ includeFeed: true, feedLimit: 12 });

  async function continuePostGift() {
    const curUser = state.bootstrap.user;
    const curLimits = state.bootstrap.limits;

    // Step 1: First-run Onboarding Survey -> Diagnostic -> Paywall -> Mood -> Main Feed
    if (!curUser.onboarding_completed) {
      const { runOnboardingFlow, runDiagnosticFlow } = await loadOnboarding();
      runOnboardingFlow({
        state,
        onComplete: async (updated) => {
          state.bootstrap = updated;
          applyThemeAndPrefs(state.bootstrap.user);
          runDiagnosticFlow({
            state,
            onFinish: async () => {
              await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
              if (state.bootstrap.limits.is_premium || state.bootstrap.user.paywall_seen) {
                await enterMainShell(state.bootstrap.initial_feed || null);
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
      const { runDiagnosticFlow } = await loadOnboarding();
      runDiagnosticFlow({
        state,
        onFinish: async () => {
          await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
          if (!state.bootstrap.user.paywall_seen && !state.bootstrap.limits.is_premium) {
            openPaywallOverlay();
          } else {
            await enterMainShell(state.bootstrap.initial_feed || null);
          }
        },
      });
      return;
    }

    // Step 3: Post-diagnostic Paywall (first time only)
    if (!curUser.paywall_seen && !curLimits.is_premium) {
      await openPaywallOverlay();
      return;
    }

    // Step 4: Daily Mood Check-in (once per day after 00:00 local time)
    if (curLimits.needs_mood_checkin) {
      const { runMoodCheckinFlow } = await loadOnboarding();
      runMoodCheckinFlow({
        state,
        onDone: async () => {
          await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
          await enterMainShell(state.bootstrap.initial_feed || null);
        },
      });
      return;
    }

    // Step 5: Main App Shell (uses pre-bundled initial_feed -> zero extra network delay!)
    await enterMainShell(state.bootstrap.initial_feed || null);
  }

  // Mount initial live UI right behind the #557DB5 liquid splash so draining cleanly uncovers it!
  if (state.bootstrap.pending_gift) {
    const { runGiftRevealFlow } = await loadGiftModal();
    runGiftRevealFlow({
      gift: state.bootstrap.pending_gift,
      onClaimed: async () => {
        await refreshBootstrap({ includeFeed: true, feedLimit: 12 });
        await continuePostGift();
      },
    });
  } else {
    await continuePostGift();
  }

  // Drain the liquid splash immediately once real content is painted (zero artificial delay!)
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  await hideSplash();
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

const tg = window.Telegram?.WebApp || null;

// Support running from GitHub Pages (subpath /<repo>/) paired with the live HTTPS FastAPI backend:
// Priority on hosted Pages: freshly deployed window.__SCROLLIFY_API_BASE__ (from cache-busted pages_config.js)
// ALWAYS wins over stale ?api= query params in old Telegram chat buttons and stale localStorage entries!
const _urlParams = new URLSearchParams(window.location.search);
const _explicitApiParam = (_urlParams.get("api") || "").trim().replace(/\/+$/, "");

function _isSafePublicHttps(url) {
  return /^https:\/\/(?!localhost\b|127\.0\.0\.1\b)/i.test(url);
}

let _runtimeConfigLoaded = false;
let _runtimeConfigPromise = null;

async function refreshRuntimeApiBase(force = false) {
  if (
    window.location.hostname === "127.0.0.1" ||
    window.location.hostname === "localhost"
  ) {
    return;
  }
  if (!force && _runtimeConfigLoaded) return;
  if (_runtimeConfigPromise) return _runtimeConfigPromise;
  _runtimeConfigPromise = (async () => {
    try {
      const resp = await fetch(`./js/pages_config.json?_=${Date.now()}`, {
        cache: "no-store",
      });
      if (resp.ok) {
        const cfg = await resp.json();
        const fresh = (cfg?.api_base || "").trim().replace(/\/+$/, "");
        if (fresh && _isSafePublicHttps(fresh)) {
          window.__SCROLLIFY_API_BASE__ = fresh;
          try {
            localStorage.removeItem("scrollify_api_base");
          } catch {
            // ignore
          }
        }
      }
    } catch {
      // keep existing window.__SCROLLIFY_API_BASE__
    } finally {
      _runtimeConfigLoaded = true;
      _runtimeConfigPromise = null;
    }
  })();
  return _runtimeConfigPromise;
}

export function getApiBase() {
  if (
    window.location.hostname === "127.0.0.1" ||
    window.location.hostname === "localhost"
  ) {
    return "";
  }
  const deployed = (window.__SCROLLIFY_API_BASE__ || "").trim().replace(/\/+$/, "");
  if (deployed && _isSafePublicHttps(deployed)) {
    try {
      localStorage.removeItem("scrollify_api_base");
    } catch {
      // ignore storage errors in restricted WebViews
    }
    return deployed;
  }
  if (_explicitApiParam && _isSafePublicHttps(_explicitApiParam)) {
    return _explicitApiParam;
  }
  try {
    const saved = (localStorage.getItem("scrollify_api_base") || "").trim().replace(/\/+$/, "");
    if (saved && _isSafePublicHttps(saved)) return saved;
  } catch {
    // ignore storage errors
  }
  return "";
}

function resolveApiUrl(path) {
  if (/^https?:\/\//i.test(path)) return path;
  return `${getApiBase()}${path}`;
}

function normalizeAssetPaths(value) {
  // Rewrite backend "./assets/..." paths only when hosted on a subpath (e.g. https://user.github.io/scrollify/)
  const prefix = window.__SCROLLIFY_ASSET_PREFIX__;
  if (!prefix || value == null) return value;
  if (typeof value === "string") {
    return value.startsWith("./assets/") ? `${prefix}${value.slice(1)}` : value;
  }
  if (Array.isArray(value)) {
    return value.map(normalizeAssetPaths);
  }
  if (typeof value === "object") {
    const out = {};
    for (const [k, v] of Object.entries(value)) {
      out[k] = normalizeAssetPaths(v);
    }
    return out;
  }
  return value;
}

export function initTelegramWebApp() {
  if (!tg) return;
  try {
    tg.ready();
    tg.expand();
    if (tg.disableVerticalSwipes) {
      tg.disableVerticalSwipes();
    }
  } catch {
    // Graceful outside Telegram
  }
}

export function syncTelegramChrome(theme) {
  const color = theme === "dark" ? "#000000" : "#F5F8FC";
  const meta = document.getElementById("meta-theme-color");
  if (meta) meta.setAttribute("content", color);
  if (!tg) return;
  try {
    tg.setHeaderColor?.(color);
    tg.setBackgroundColor?.(color);
  } catch {
    // Older clients
  }
}

export function haptic(kind = "light") {
  try {
    if (tg?.HapticFeedback) {
      if (kind === "success" || kind === "error" || kind === "warning") {
        tg.HapticFeedback.notificationOccurred(kind);
      } else if (kind === "selection") {
        tg.HapticFeedback.selectionChanged();
      } else {
        tg.HapticFeedback.impactOccurred(kind);
      }
      return;
    }
  } catch {
    // ignore
  }
}

function getHeaders() {
  const headers = {
    "Content-Type": "application/json",
    "X-Timezone-Offset": String(-new Date().getTimezoneOffset()),
  };
  if (tg?.initData) {
    headers["X-Telegram-Init-Data"] = tg.initData;
  } else {
    const devUid = new URLSearchParams(window.location.search).get("dev_user") || localStorage.getItem("scrollify_dev_uid") || "900001";
    headers["X-Dev-User-Id"] = devUid;
  }
  return headers;
}

const offlineBanner = () => document.getElementById("offline-banner");

export function showOfflineBanner(visible) {
  const el = offlineBanner();
  if (!el) return;
  el.classList.toggle("hidden", !visible);
}

export async function apiRequest(path, options = {}) {
  const method = options.method || "GET";
  const body = options.body !== undefined ? JSON.stringify(options.body) : undefined;
  const maxAttempts = method === "GET" ? 2 : 1;

  // Use synchronous window.__SCROLLIFY_API_BASE__ immediately (zero extra startup RTT!).
  // Only fetch pages_config.json upfront if no base URL was injected, or on network failure.
  if (!_runtimeConfigLoaded && !getApiBase()) {
    await refreshRuntimeApiBase(false);
  }

  let lastErr;
  for (let attempt = 0; attempt < maxAttempts; attempt++) {
    try {
      const resp = await fetch(resolveApiUrl(path), {
        method,
        mode: "cors",
        credentials: "omit",
        cache: "no-store",
        signal: options.signal,
        headers: { ...getHeaders(), ...(options.headers || {}) },
        body,
      });
      showOfflineBanner(false);
      if (!resp.ok) {
        const detail = await resp.json().catch(() => ({}));
        const err = new Error(detail.detail || `HTTP ${resp.status}`);
        err.status = resp.status;
        err.payload = detail;
        throw err;
      }
      if (options.rawResponse) return resp;
      return normalizeAssetPaths(await resp.json());
    } catch (err) {
      if (err?.name === "AbortError" || options.signal?.aborted) {
        throw err;
      }
      lastErr = err;
      if (err instanceof TypeError || !navigator.onLine) {
        showOfflineBanner(true);
        await refreshRuntimeApiBase(true);
        await new Promise((r) => setTimeout(r, 600));
        continue;
      }
      throw err;
    }
  }
  throw lastErr;
}

export const api = {
  bootstrap: (opts = {}) => {
    const qs = new URLSearchParams();
    if (opts.includeFeed) {
      qs.set("include_feed", "1");
      if (opts.feedLimit) qs.set("feed_limit", String(opts.feedLimit));
    }
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiRequest(`/api/bootstrap${suffix}`);
  },
  submitOnboarding: (payload) => apiRequest("/api/onboarding", { method: "POST", body: payload }),
  markPaywallSeen: () => apiRequest("/api/paywall/seen", { method: "POST" }),
  submitMood: (mood) => apiRequest("/api/mood", { method: "POST", body: { mood } }),

  diagNext: (answered) => apiRequest("/api/diagnostic/next", { method: "POST", body: { answered } }),
  diagComplete: (answered) => apiRequest("/api/diagnostic/complete", { method: "POST", body: { answered } }),
  diagSkip: () => apiRequest("/api/diagnostic/skip", { method: "POST" }),
  diagLatest: () => apiRequest("/api/diagnostic/latest"),

  getFeed: (topicId = null, limit = 36, opts = {}) => {
    const qs = new URLSearchParams({ limit: String(limit) });
    if (topicId) qs.set("topic_id", topicId);
    return apiRequest(`/api/feed?${qs.toString()}`, opts);
  },
  recordSwipe: (payload) => apiRequest("/api/feed/swipe", { method: "POST", body: payload }),
  acknowledgeStudy: (material_id) => apiRequest("/api/feed/study", { method: "POST", body: { material_id } }),
  requestHint: (material_id, stage) => apiRequest("/api/feed/hint", { method: "POST", body: { material_id, stage } }),
  submitAnswer: (payload) => apiRequest("/api/feed/answer", { method: "POST", body: payload }),

  getMap: (opts = {}) => apiRequest("/api/materials/map", opts),
  getLearnPath: (opts = {}) => apiRequest("/api/learn/path", opts),
  getLearnTopic: (topicId, opts = {}) => apiRequest(`/api/learn/topics/${encodeURIComponent(topicId)}`, opts),
  startLesson: (topicId, lessonId, restart = false) =>
    apiRequest(`/api/learn/lessons/${encodeURIComponent(topicId)}/${encodeURIComponent(lessonId)}/start`, {
      method: "POST",
      body: { restart },
    }),
  submitLessonStep: (topicId, lessonId, step_index, answer, hints_used = 0, response_time_ms = 0, attempt_num = 3) =>
    apiRequest(`/api/learn/lessons/${encodeURIComponent(topicId)}/${encodeURIComponent(lessonId)}/step`, {
      method: "POST",
      body: { step_index, answer, hints_used, response_time_ms, attempt_num },
    }),
  completeLesson: (topicId, lessonId) =>
    apiRequest(`/api/learn/lessons/${encodeURIComponent(topicId)}/${encodeURIComponent(lessonId)}/complete`, {
      method: "POST",
    }),
  startSectionPlacement: (sectionId) =>
    apiRequest(`/api/learn/sections/${encodeURIComponent(sectionId)}/placement/start`, {
      method: "POST",
    }),
  submitSectionPlacement: (sectionId, answers) =>
    apiRequest(`/api/learn/sections/${encodeURIComponent(sectionId)}/placement/submit`, {
      method: "POST",
      body: { answers },
    }),
  getSaved: (opts = {}) => apiRequest("/api/saved", opts),
  toggleSave: (material_id) => apiRequest("/api/saved/toggle", { method: "POST", body: { material_id } }),

  getPet: (opts = {}) => apiRequest("/api/pet", opts),
  namePet: (name) => apiRequest("/api/pet/name", { method: "POST", body: { name } }),
  interactPet: () => apiRequest("/api/pet/interact", { method: "POST" }),
  buyItem: (item_id) => apiRequest("/api/pet/shop/buy", { method: "POST", body: { item_id } }),
  equipItem: (item_id, equip) => apiRequest("/api/pet/equip", { method: "POST", body: { item_id, equip } }),

  getProfile: (opts = {}) => apiRequest("/api/profile", opts),
  updateSettings: (payload) => apiRequest("/api/settings", { method: "PATCH", body: payload }),
  retakeDiagnostic: () => apiRequest("/api/profile/retake-diagnostic", { method: "POST" }),
  deleteAccount: () => apiRequest("/api/account", { method: "DELETE" }),

  getSubscription: () => apiRequest("/api/subscription"),
  createStarsInvoice: () => apiRequest("/api/subscription/create-invoice", { method: "POST" }),
  sandboxSubscription: (action) => apiRequest("/api/subscription/test-sandbox", { method: "POST", body: { action } }),

  // Gift Reveal & Admin Panel endpoints
  getPendingGift: () => apiRequest("/api/gifts/pending"),
  claimGift: (giftId) => apiRequest(`/api/gifts/${giftId}/claim`, { method: "POST" }),

  adminMe: () => apiRequest("/api/admin/me"),
  adminStats: (period = "7d") => apiRequest(`/api/admin/stats?period=${encodeURIComponent(period)}`),
  adminUsers: (q = "", offset = 0, limit = 30) => {
    const qs = new URLSearchParams({ q, offset: String(offset), limit: String(limit) });
    return apiRequest(`/api/admin/users?${qs.toString()}`);
  },
  adminUserDetail: (userId) => apiRequest(`/api/admin/users/${userId}`),
  adminSendGift: (payload) => apiRequest("/api/admin/gifts", { method: "POST", body: payload }),
  adminGifts: (limit = 50) => apiRequest(`/api/admin/gifts?limit=${limit}`),

  ttsRaw: (text, lang) => apiRequest("/api/tts", { method: "POST", body: { text, lang }, rawResponse: true }),
};

export function openTelegramInvoice(invoiceLink, onClosed) {
  if (tg?.openInvoice && invoiceLink) {
    tg.openInvoice(invoiceLink, (status) => onClosed?.(status));
    return true;
  }
  return false;
}

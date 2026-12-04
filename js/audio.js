import { api, haptic } from "./api.js";

let currentAudio = null;
const memoryCache = new Map();

// Global Sound Effects engine state
let sfxEnabled = true;
const SFX_NAMES = [
  "correct",
  "wrong",
  "oranges",
  "achievement",
  "topic_complete",
  "pet_tap",
  "gift",
  "purchase",
  "topic_unlock",
];
const sfxBufferCache = new Map();
const sfxFetching = new Map();
let audioCtx = null;
let sfxCompressor = null;

function ensureAudioCtx() {
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) return null;
  if (!audioCtx) audioCtx = new Ctx();
  if (audioCtx.state === "suspended") {
    audioCtx.resume().catch(() => {});
  }
  if (!sfxCompressor) {
    sfxCompressor = audioCtx.createDynamicsCompressor();
    sfxCompressor.threshold.value = -6;
    sfxCompressor.ratio.value = 8;
    sfxCompressor.connect(audioCtx.destination);
  }
  return audioCtx;
}

export function setSfxEnabled(enabled) {
  sfxEnabled = enabled !== false;
}

export function isSfxEnabled() {
  return sfxEnabled;
}

function sfxUrlFor(name) {
  return `./assets/sounds/${name}.mp3`;
}

async function loadSfxBuffer(name) {
  if (sfxBufferCache.has(name)) return sfxBufferCache.get(name);
  if (sfxFetching.has(name)) return sfxFetching.get(name);

  const p = (async () => {
    try {
      const ctx = ensureAudioCtx();
      if (!ctx) return null;
      const resp = await fetch(sfxUrlFor(name), { cache: "force-cache" });
      if (!resp.ok) return null;
      const arr = await resp.arrayBuffer();
      const decoded = await ctx.decodeAudioData(arr);
      sfxBufferCache.set(name, decoded);
      return decoded;
    } catch {
      return null;
    } finally {
      sfxFetching.delete(name);
    }
  })();

  sfxFetching.set(name, p);
  return p;
}

export function preloadSfx() {
  if (!sfxEnabled) return;
  SFX_NAMES.forEach((name) => {
    loadSfxBuffer(name).catch(() => {});
  });
}

export function playSfx(name, { delayMs = 0, gain = 0.78 } = {}) {
  if (!sfxEnabled || !name) return;

  const trigger = async () => {
    if (!sfxEnabled) return;
    try {
      const ctx = ensureAudioCtx();
      if (ctx) {
        const buf = await loadSfxBuffer(name);
        if (buf && ctx.state === "running") {
          const src = ctx.createBufferSource();
          src.buffer = buf;
          const g = ctx.createGain();
          g.gain.value = gain;
          src.connect(g);
          g.connect(sfxCompressor || ctx.destination);
          src.start(0);
          return;
        }
      }
    } catch {
      // Fall through to HTMLAudio fallback
    }

    try {
      const el = new Audio(sfxUrlFor(name));
      el.volume = Math.min(1, Math.max(0, gain));
      el.play().catch(() => {});
    } catch {
      // Autoplay restriction before gesture — safely ignore
    }
  };

  if (delayMs > 0) {
    setTimeout(trigger, delayMs);
  } else {
    trigger();
  }
}

export async function speakText(text, lang = "en", triggerBtn = null) {
  if (!text) return;
  haptic("light");

  // Stop previous playback cleanly
  if (currentAudio) {
    currentAudio.pause();
    currentAudio = null;
  }
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }

  const setSpeaking = (active) => {
    if (triggerBtn) triggerBtn.classList.toggle("is-speaking", active);
  };

  setSpeaking(true);
  const cacheKey = `${lang}:${text.trim().toLowerCase()}`;

  try {
    if (memoryCache.has(cacheKey)) {
      await playBlobUrl(memoryCache.get(cacheKey));
      setSpeaking(false);
      return;
    }

    const resp = await api.ttsRaw(text, lang);
    const contentType = resp.headers.get("content-type") || "";
    if (contentType.includes("audio/")) {
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      memoryCache.set(cacheKey, url);
      await playBlobUrl(url);
      setSpeaking(false);
      return;
    }

    const data = await resp.json();
    if (data.mode === "disabled") {
      setSpeaking(false);
      return;
    }
    await speakBrowserFallback(data.text || text, data.lang || (lang.startsWith("ru") ? "ru-RU" : "en-US"));
  } catch {
    await speakBrowserFallback(text, lang.startsWith("ru") ? "ru-RU" : "en-US");
  } finally {
    setSpeaking(false);
  }
}

function playBlobUrl(url) {
  return new Promise((resolve) => {
    const audio = new Audio(url);
    audio.volume = 1.0;
    currentAudio = audio;
    try {
      const ctx = ensureAudioCtx();
      if (ctx) {
        const src = ctx.createMediaElementSource(audio);
        const gain = ctx.createGain();
        gain.gain.value = 1.65;
        const limiter = ctx.createDynamicsCompressor();
        limiter.threshold.value = -3;
        limiter.ratio.value = 12;
        src.connect(gain);
        gain.connect(limiter);
        limiter.connect(ctx.destination);
      }
    } catch {
      // Fallback to direct 100% volume HTMLAudioElement
    }
    audio.onended = () => resolve();
    audio.onerror = () => resolve();
    audio.play().catch(() => resolve());
  });
}

function speakBrowserFallback(text, langTag) {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window)) {
      resolve();
      return;
    }
    try {
      const utt = new SpeechSynthesisUtterance(text);
      utt.lang = langTag;
      utt.volume = 1.0;
      utt.rate = 0.92;
      utt.pitch = 1.0;
      const voices = window.speechSynthesis.getVoices();
      const match = voices.find((v) => v.lang.toLowerCase().startsWith(langTag.slice(0, 2).toLowerCase()));
      if (match) utt.voice = match;
      utt.onend = () => resolve();
      utt.onerror = () => resolve();
      window.speechSynthesis.speak(utt);
    } catch {
      resolve();
    }
  });
}

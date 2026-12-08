import { api, haptic } from "./api.js?v=1796738671";

let currentAudio = null;
const memoryCache = new Map();
const sfxCache = new Map();
const sfxPending = new Map();

async function loadAnswerSfxBuffer(kind) {
  if (sfxCache.has(kind)) return sfxCache.get(kind);
  if (sfxPending.has(kind)) return sfxPending.get(kind);

  const p = (async () => {
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") await audioCtx.resume().catch(() => {});
      const resp = await fetch(`./assets/sounds/${kind}.mp3?v=4`, { cache: "force-cache" });
      if (!resp.ok) return null;
      const arr = await resp.arrayBuffer();
      const buf = await audioCtx.decodeAudioData(arr);
      sfxCache.set(kind, buf);
      return buf;
    } catch {
      return null;
    } finally {
      sfxPending.delete(kind);
    }
  })();

  sfxPending.set(kind, p);
  return p;
}

export function playTapPop() {
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    if (!audioCtx) audioCtx = new Ctx();
    if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(520, now);
    osc.frequency.exponentialRampToValueAtTime(760, now + 0.045);
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.linearRampToValueAtTime(0.08, now + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.065);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + 0.07);
  } catch {
    // Ignore autoplay restriction
  }
}

export function playAnswerSfx(isCorrect) {
  const kind = isCorrect ? "correct" : "wrong";
  (async () => {
    try {
      const buf = await loadAnswerSfxBuffer(kind);
      if (buf && audioCtx && audioCtx.state === "running") {
        const src = audioCtx.createBufferSource();
        src.buffer = buf;
        const gain = audioCtx.createGain();
        gain.gain.value = 0.72;
        src.connect(gain);
        gain.connect(audioCtx.destination);
        src.start(0);
        return;
      }
    } catch {
      // Fallback to HTMLAudioElement
    }
    try {
      const audio = new Audio(`./assets/sounds/${kind}.mp3?v=4`);
      audio.volume = 0.72;
      audio.play().catch(() => {});
    } catch {
      // Ignore browser autoplay block
    }
  })();
}

export async function speakText(text, lang = "en", triggerBtn = null, { rate = 1.0 } = {}) {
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
      await playBlobUrl(memoryCache.get(cacheKey), rate);
      setSpeaking(false);
      return;
    }

    const resp = await api.ttsRaw(text, lang);
    const contentType = resp.headers.get("content-type") || "";
    if (contentType.includes("audio/")) {
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      memoryCache.set(cacheKey, url);
      await playBlobUrl(url, rate);
      setSpeaking(false);
      return;
    }

    const data = await resp.json();
    if (data.mode === "disabled") {
      setSpeaking(false);
      return;
    }
    await speakBrowserFallback(data.text || text, data.lang || (lang.startsWith("ru") ? "ru-RU" : "en-US"), rate);
  } catch {
    await speakBrowserFallback(text, lang.startsWith("ru") ? "ru-RU" : "en-US", rate);
  } finally {
    setSpeaking(false);
  }
}

let audioCtx = null;

function playBlobUrl(url, rate = 1.0) {
  return new Promise((resolve) => {
    const audio = new Audio(url);
    audio.volume = 1.0;
    audio.playbackRate = Math.max(0.55, Math.min(1.25, Number(rate) || 1.0));
    if ("preservesPitch" in audio) audio.preservesPitch = true;
    currentAudio = audio;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) {
        if (!audioCtx) audioCtx = new Ctx();
        if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
        const src = audioCtx.createMediaElementSource(audio);
        const gain = audioCtx.createGain();
        gain.gain.value = 1.65;
        const limiter = audioCtx.createDynamicsCompressor();
        limiter.threshold.value = -3;
        limiter.ratio.value = 12;
        src.connect(gain);
        gain.connect(limiter);
        limiter.connect(audioCtx.destination);
      }
    } catch {
      // Fallback to direct 100% volume HTMLAudioElement
    }
    audio.onended = () => resolve();
    audio.onerror = () => resolve();
    audio.play().catch(() => resolve());
  });
}

function speakBrowserFallback(text, langTag, rate = 1.0) {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window)) {
      resolve();
      return;
    }
    try {
      const utt = new SpeechSynthesisUtterance(text);
      utt.lang = langTag;
      utt.volume = 1.0;
      utt.rate = Math.max(0.55, Math.min(1.15, (Number(rate) || 1.0) * 0.92));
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

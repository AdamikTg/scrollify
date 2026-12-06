"""
Generate a crisp, warm, studio-quality Duolingo-inspired correct-answer chime (`assets/sounds/correct.mp3`).
- Primary path: calls ElevenLabs Sound Generation API when ELEVENLABS_API_KEY is configured in `.env`.
- Fallback path (when ELEVENLABS_API_KEY is empty): renders a high-craft 48kHz stereo acoustic
  marimba + celesta two-note rising chime with realistic wooden mallet transient, harmonic partial decay,
  subtle stereo width, and soft hall tail (encoded at 192kbps MP3 via ffmpeg).
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np

ROOT = Path(r"d:\Загрузки\scrollify google")
OUT_MP3 = ROOT / "assets" / "sounds" / "correct.mp3"
TMP_WAV = ROOT / "assets" / "sounds" / "_correct_master.wav"


def read_elevenlabs_key() -> str:
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                return line.split("=", 1)[1].strip()
    return ""


def generate_via_elevenlabs(api_key: str) -> bool:
    url = "https://api.elevenlabs.io/v1/sound-generation"
    payload = json.dumps(
        {
            "text": (
                "Clean joyful mobile language app correct answer chime, warm wooden marimba and soft "
                "crystalline bell playing a bright ascending two-note fifth interval, crisp attack, "
                "gentle velvety decay, studio quality UI sound effect, no background noise"
            ),
            "duration_seconds": 0.65,
            "prompt_influence": 0.45,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            audio_bytes = resp.read()
        if len(audio_bytes) > 2000:
            OUT_MP3.write_bytes(audio_bytes)
            print(f"[ElevenLabs] Generated studio correct.mp3 ({len(audio_bytes)} bytes)")
            return True
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        print(f"[ElevenLabs] HTTP {exc.code}: {body[:300]}")
    except Exception as exc:
        print(f"[ElevenLabs] Failed: {exc}")
    return False


def synthesize_studio_marimba_chime() -> None:
    sr = 48000
    dur = 0.72
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float64) / sr
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    rng = np.random.default_rng(42)

    def add_note(start_s: float, freq: float, amp: float, decay_s: float, pan: float, sparkle: float = 0.22):
        idx0 = int(start_s * sr)
        if idx0 >= n:
            return
        nt = t[: n - idx0]
        # Crisp wooden mallet attack (3.5ms rise) + smooth exponential body decay
        attack = 1.0 - np.exp(-nt / 0.0028)
        env1 = attack * np.exp(-nt / decay_s)
        env2 = attack * np.exp(-nt / (decay_s * 0.42))
        env3 = attack * np.exp(-nt / (decay_s * 0.20))
        env4 = attack * np.exp(-nt / (decay_s * 0.11))

        # Acoustic marimba/celesta partial spectrum (fundamental + octave + warm 3rd + subtle shimmer)
        sig = (
            1.00 * env1 * np.sin(2 * np.pi * freq * nt)
            + 0.34 * env2 * np.sin(2 * np.pi * (freq * 2.0) * nt + 0.15)
            + sparkle * env3 * np.sin(2 * np.pi * (freq * 3.0) * nt + 0.4)
            + (sparkle * 0.45) * env4 * np.sin(2 * np.pi * (freq * 4.01) * nt)
        )
        # Subtle soft wooden mallet tap transient (band-limited impulse, zero harsh click)
        mallet_env = np.exp(-nt / 0.0045) * np.sin(2 * np.pi * (freq * 1.5) * nt)
        noise_tap = rng.normal(0, 1, len(nt)) * np.exp(-nt / 0.003) * 0.045
        sig = amp * (sig + 0.18 * mallet_env + noise_tap)

        # Gentle stereo micro-chorus (slight phase spread for plush studio width)
        sig_r = amp * (
            1.00 * env1 * np.sin(2 * np.pi * (freq * 1.0012) * nt + 0.08)
            + 0.34 * env2 * np.sin(2 * np.pi * (freq * 2.0015) * nt + 0.25)
            + sparkle * env3 * np.sin(2 * np.pi * (freq * 3.0) * nt + 0.5)
            + (sparkle * 0.45) * env4 * np.sin(2 * np.pi * (freq * 4.01) * nt)
            + 0.18 * mallet_env
        )
        gain_l = np.cos((pan + 1) * np.pi / 4)
        gain_r = np.sin((pan + 1) * np.pi / 4)
        left[idx0:] += sig * gain_l
        right[idx0:] += sig_r * gain_r

    # Iconic bright ascending Duolingo-like major-sixth / fifth chime: F5 -> A5 -> C6 sparkle
    add_note(0.005, 698.46, 0.56, 0.22, pan=-0.16, sparkle=0.18)   # F5 warm wooden body
    add_note(0.088, 880.00, 0.62, 0.26, pan=0.05, sparkle=0.22)    # A5 bright lift
    add_note(0.165, 1046.50, 0.68, 0.36, pan=0.16, sparkle=0.28)   # C6 joyful crystal resolution
    add_note(0.165, 523.25, 0.22, 0.34, pan=-0.05, sparkle=0.06)   # C5 subtle warm foundation

    # Soft multi-tap studio room ambience (velvet tail, zero mud)
    rev_l = left.copy()
    rev_r = right.copy()
    for delay_ms, gain in [(23, 0.14), (47, 0.10), (79, 0.065), (118, 0.038)]:
        d = int(sr * delay_ms / 1000)
        if d < n:
            rev_l[d:] += right[: n - d] * gain
            rev_r[d:] += left[: n - d] * gain

    # Gentle warm soft-clip + normalize to -2.2 dBFS + clean tail fade-out
    stereo = np.stack([rev_l, rev_r], axis=1)
    fade_len = int(sr * 0.06)
    stereo[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None]
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = np.tanh((stereo / peak) * 1.15)
    stereo = stereo / (np.max(np.abs(stereo)) + 1e-9) * 0.78

    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(TMP_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(TMP_WAV), "-codec:a", "libmp3lame", "-b:a", "192k", str(OUT_MP3)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    TMP_WAV.unlink(missing_ok=True)
    print(f"[Studio DSP Fallback] Rendered crisp marimba/celesta correct.mp3 ({OUT_MP3.stat().st_size} bytes)")


if __name__ == "__main__":
    key = read_elevenlabs_key()
    if key:
        if not generate_via_elevenlabs(key):
            synthesize_studio_marimba_chime()
    else:
        print("[Notice] ELEVENLABS_API_KEY is empty in .env; rendering high-craft studio fallback chime.")
        synthesize_studio_marimba_chime()

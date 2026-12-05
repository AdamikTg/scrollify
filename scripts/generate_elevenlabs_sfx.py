"""Generate Scrollify's two core answer SFX (correct.mp3 & wrong.mp3) via ElevenLabs Sound Effects API.

Usage:
    # With ELEVENLABS_API_KEY configured in .env or environment:
    python scripts/generate_elevenlabs_sfx.py

    # Offline warm felt-marimba fallback when ELEVENLABS_API_KEY is not set:
    python scripts/generate_elevenlabs_sfx.py --local-fallback
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOUNDS_DIR = ROOT / "assets" / "sounds"
ENV_PATH = ROOT / ".env"

SFX_SPECS: list[dict] = [
    {
        "id": "correct",
        "duration": 0.65,
        "prompt_influence": 0.45,
        "prompt": (
            "Short pleasant modern mobile learning app positive answer chime, two warm rising "
            "notes played on soft felt-mallet marimba and gentle kalimba, major third interval, "
            "clean dry UI sound effect, encouraging and smooth, not sharp or loud."
        ),
    },
    {
        "id": "wrong",
        "duration": 0.55,
        "prompt_influence": 0.45,
        "prompt": (
            "Soft neutral mobile UI wrong answer cue, muted gentle wooden marimba double tap "
            "stepping softly down a whole tone, warm felt dampening, calm and non-irritating, "
            "never harsh or buzzing, clean dry UI audio."
        ),
    },
]


def load_api_key() -> str:
    env_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if env_key:
        return env_key
    if ENV_PATH.exists():
        for raw_line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "ELEVENLABS_API_KEY":
                return v.strip().strip('"').strip("'")
    return ""


def find_ffmpeg() -> str:
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    winget_root = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if winget_root.exists():
        matches = list(winget_root.glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"))
        if matches:
            return str(matches[0])
    raise RuntimeError("ffmpeg binary not found")


def generate_via_elevenlabs(api_key: str, spec: dict, out_path: Path) -> None:
    payload = json.dumps(
        {
            "text": spec["prompt"],
            "duration_seconds": spec["duration"],
            "prompt_influence": spec["prompt_influence"],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
        data=payload,
        method="POST",
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        out_path.write_bytes(resp.read())


def synth_local_fallback(sound_id: str, out_path: Path, ffmpeg_bin: str) -> None:
    sr = 44100
    if sound_id == "correct":
        total_sec = 0.54
        notes = [
            (0.00, 523.25, 0.24, 0.56, "marimba"),
            (0.08, 659.25, 0.42, 0.62, "marimba"),
            (0.08, 1318.51, 0.26, 0.14, "celesta"),
        ]
    else:
        total_sec = 0.46
        notes = [
            (0.00, 293.66, 0.20, 0.48, "muted"),
            (0.11, 246.94, 0.30, 0.42, "muted"),
        ]

    n_samples = int(sr * total_sec)
    left = [0.0] * n_samples
    right = [0.0] * n_samples

    for start_t, freq, dur, amp, timbre in notes:
        i0 = max(0, int(start_t * sr))
        n_note = int(dur * sr)
        for j in range(n_note):
            idx = i0 + j
            if idx >= n_samples:
                break
            t = j / sr
            attack = 1.0 - math.exp(-t / (0.008 if timbre != "muted" else 0.014))
            env = attack * math.exp(-t / max(0.03, dur * 0.34))
            if dur - t < 0.025:
                env *= max(0.0, (dur - t) / 0.025)

            if timbre == "marimba":
                s = (
                    math.sin(2.0 * math.pi * freq * t)
                    + 0.24 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-t * 14.0)
                    + 0.14 * math.sin(2.0 * math.pi * freq * 3.98 * t) * math.exp(-t * 28.0)
                )
            elif timbre == "celesta":
                s = (
                    math.sin(2.0 * math.pi * freq * t)
                    + 0.30 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-t * 6.5)
                )
            else:
                s = (
                    math.sin(2.0 * math.pi * freq * t)
                    + 0.18 * math.sin(2.0 * math.pi * freq * 1.48 * t) * math.exp(-t * 22.0)
                )
            val = s * env * amp * 0.52
            left[idx] += val
            right[idx] += val

    pcm = bytearray()
    for l_val, r_val in zip(left, right):
        lc = max(-0.92, min(0.92, math.tanh(l_val)))
        rc = max(-0.92, min(0.92, math.tanh(r_val)))
        pcm.extend(struct.pack("<hh", int(lc * 32767), int(rc * 32767)))

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)
    try:
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(pcm))
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(wav_path),
                "-af",
                "lowpass=f=7200,highpass=f=65",
                "-ar",
                "44100",
                "-b:a",
                "192k",
                str(out_path),
            ],
            check=True,
        )
    finally:
        wav_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--local-fallback", action="store_true")
    args = parser.parse_args()

    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    api_key = "" if args.local_fallback else load_api_key()

    if api_key:
        for spec in SFX_SPECS:
            out_path = SOUNDS_DIR / f"{spec['id']}.mp3"
            generate_via_elevenlabs(api_key, spec, out_path)
            print(f"[ElevenLabs] Generated {out_path.name} ({out_path.stat().st_size} bytes)")
    elif args.local_fallback:
        ff = find_ffmpeg()
        for spec in SFX_SPECS:
            out_path = SOUNDS_DIR / f"{spec['id']}.mp3"
            synth_local_fallback(spec["id"], out_path, ff)
            print(f"[Local Fallback] Generated {out_path.name} ({out_path.stat().st_size} bytes)")
    else:
        raise SystemExit(
            "ELEVENLABS_API_KEY is empty in .env/environment. Set it to generate via ElevenLabs, "
            "or pass --local-fallback."
        )


if __name__ == "__main__":
    main()

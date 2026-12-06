"""Optimize Scrollify PNG/WebP assets for fast Telegram Mini App startup with crisp 2x Retina clarity."""
from __future__ import annotations

import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
BACKUP = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9\scratch\assets_orig_backup")

# Target crisp 2x/3x Retina dimensions per asset role
TARGETS = {
    "nav": (96, 96),        # rendered at 24-28px (3.5x DPR crisp!)
    "avatars": (128, 128),  # rendered at 38-44px (3x DPR crisp!)
    "topics": (144, 144),   # rendered at 44-52px (3x DPR crisp!)
    "moods": (160, 160),    # rendered at 48-64px
    "cards": (384, 384),    # rendered at 156-200px (2x Retina crisp!)
    "mascot": (384, 384),   # rendered at 120-184px (2x Retina crisp!)
}


def optimize_png(path: Path, max_size: tuple[int, int]) -> tuple[int, int]:
    before = path.stat().st_size
    im = Image.open(path).convert("RGBA")
    if im.width > max_size[0] or im.height > max_size[1]:
        im.thumbnail(max_size, Image.Resampling.LANCZOS)
    # High-fidelity 256-color RGBA palette quantization (pngquant-equivalent in Pillow)
    quant = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    tmp = path.with_suffix(".opt.png")
    quant.save(tmp, format="PNG", optimize=True)
    after = tmp.stat().st_size
    if after < before:
        tmp.replace(path)
        return before, after
    tmp.unlink(missing_ok=True)
    return before, before


def main() -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    total_before = 0
    total_after = 0

    for folder, dims in TARGETS.items():
        d = ASSETS / folder
        if not d.exists():
            continue
        f_before = 0
        f_after = 0
        for p in sorted(d.glob("*.png")):
            bkp = BACKUP / folder / p.name
            if not bkp.exists():
                bkp.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, bkp)
            b, a = optimize_png(p, dims)
            f_before += b
            f_after += a
        total_before += f_before
        total_after += f_after
        print(f"[{folder:8s}] {f_before/1024:7.1f} KB -> {f_after/1024:6.1f} KB (-{(1 - f_after/max(1,f_before))*100:4.1f}%)")

    # Generate ultra-light WebP for splash mascot & nav icons
    splash_png = ASSETS / "mascot" / "capybara_splash.png"
    if splash_png.exists():
        im = Image.open(BACKUP / "mascot" / "capybara_splash.png").convert("RGBA")
        im.thumbnail((384, 384), Image.Resampling.LANCZOS)
        splash_webp = ASSETS / "mascot" / "capybara_splash.webp"
        im.save(splash_webp, format="WEBP", quality=86, method=6)
        print(f"[splash webp] {splash_webp.name}: {splash_webp.stat().st_size/1024:.1f} KB (vs orig {(BACKUP / 'mascot' / 'capybara_splash.png').stat().st_size/1024:.1f} KB)")

    print(f"TOTAL PNG SAVINGS: {total_before/1024:.1f} KB -> {total_after/1024:.1f} KB (-{(1 - total_after/max(1,total_before))*100:.1f}%)")


if __name__ == "__main__":
    main()

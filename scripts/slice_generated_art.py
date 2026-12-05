"""Slice generated 2x4 avatar sheet and 2x2 capybara poses sheet into clean transparent PNGs."""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"d:\Загрузки\scrollify google")
BRAIN = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9")
sys.path.insert(0, str(ROOT / "scripts"))
from process_assets import remove_white_bg_clean  # noqa: E402


def slice_avatars() -> None:
    src = BRAIN / "scrollify_avatar_grid_2x4_1796476312814.jpg"
    out_dir = ROOT / "assets" / "avatars"
    out_dir.mkdir(parents=True, exist_ok=True)

    im = Image.open(src).convert("RGBA")
    w, h = im.size
    cell_w = w / 4.0
    cell_h = h / 2.0

    idx = 1
    for r in range(2):
        for c in range(4):
            box = (int(round(c * cell_w)), int(round(r * cell_h)), int(round((c + 1) * cell_w)), int(round((r + 1) * cell_h)))
            cell = im.crop(box)
            arr = np.array(cell)
            # Non-white pixels (dist from pure white > 14) locate the exact circular badge
            non_white = (255 - arr[:, :, 0] > 14) | (255 - arr[:, :, 1] > 14) | (255 - arr[:, :, 2] > 14)
            ys, xs = np.where(non_white)
            x0, x1 = int(xs.min()), int(xs.max()) + 1
            y0, y1 = int(ys.min()), int(ys.max()) + 1
            # Square crop tightly around circular badge (inset 2px to drop any outer jpeg anti-alias fringe)
            cx = (x0 + x1) / 2.0
            cy = (y0 + y1) / 2.0
            rad = min(x1 - x0, y1 - y0) / 2.0 - 2.0
            sq = cell.crop((int(round(cx - rad)), int(round(cy - rad)), int(round(cx + rad)), int(round(cy + rad))))
            sq = sq.resize((256, 256), Image.Resampling.LANCZOS)

            # Smooth 4x supersampled circular alpha mask
            mask_big = Image.new("L", (1024, 1024), 0)
            ImageDraw.Draw(mask_big).ellipse((4, 4, 1020, 1020), fill=255)
            mask = mask_big.resize((256, 256), Image.Resampling.LANCZOS)
            sq.putalpha(mask)

            out_path = out_dir / f"avatar_{idx}.png"
            sq.save(out_path, format="PNG", optimize=True)
            print(f"Saved {out_path.name} ({out_path.stat().st_size} bytes)")
            idx += 1


def slice_capybara_poses() -> None:
    src = BRAIN / "capybara_poses_grid_v2_1796476364408.jpg"
    out_dir = ROOT / "assets" / "mascot"
    out_dir.mkdir(parents=True, exist_ok=True)

    im = Image.open(src).convert("RGBA")
    w, h = im.size
    hw, hh = w // 2, h // 2
    names = [
        ("capybara_celebrate.png", (0, 0, hw, hh)),
        ("capybara_thinking.png", (hw, 0, w, hh)),
        ("capybara_sleepy.png", (0, hh, hw, h)),
        ("capybara_wave.png", (hw, hh, w, h)),
    ]

    for fname, box in names:
        cell = im.crop(box)
        clean = remove_white_bg_clean(cell)
        arr = np.array(clean)
        ys, xs = np.where(arr[:, :, 3] > 20)
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        crop = clean.crop((x0, y0, x1, y1))
        cw, ch = crop.size
        scale = min(464 / cw, 464 / ch)
        nw, nh = int(round(cw * scale)), int(round(ch * scale))
        resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        canvas.paste(resized, ((512 - nw) // 2, (512 - nh) // 2), resized)
        out_path = out_dir / fname
        canvas.save(out_path, format="PNG", optimize=True)
        print(f"Saved {out_path.name} ({out_path.stat().st_size} bytes)")


def build_verify_sheets() -> None:
    scratch = BRAIN / "scratch"
    scratch.mkdir(parents=True, exist_ok=True)

    # Dark checker/slate sheet so any white fringe is immediately visible!
    av_sheet = Image.new("RGBA", (4 * 140, 2 * 140), (24, 30, 42, 255))
    for i in range(8):
        im = Image.open(ROOT / "assets" / "avatars" / f"avatar_{i+1}.png").resize((116, 116), Image.Resampling.LANCZOS)
        r, c = divmod(i, 4)
        av_sheet.paste(im, (c * 140 + 12, r * 140 + 12), im)
    av_sheet.save(scratch / "verify_avatars_dark.png")

    cp_sheet = Image.new("RGBA", (4 * 220, 240), (24, 30, 42, 255))
    for i, fname in enumerate(("capybara_celebrate.png", "capybara_thinking.png", "capybara_sleepy.png", "capybara_wave.png")):
        im = Image.open(ROOT / "assets" / "mascot" / fname).resize((196, 196), Image.Resampling.LANCZOS)
        cp_sheet.paste(im, (i * 220 + 12, 22), im)
    cp_sheet.save(scratch / "verify_capy_poses_dark.png")
    print("Verification contact sheets saved on dark slate background!")


if __name__ == "__main__":
    slice_avatars()
    slice_capybara_poses()
    build_verify_sheets()

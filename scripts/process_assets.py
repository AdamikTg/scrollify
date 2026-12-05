from __future__ import annotations

import collections
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def remove_white_bg_clean(img: Image.Image, bg_thresh: int = 232, fringe_radius: int = 2) -> Image.Image:
    """
    Studio-grade exterior white-background removal with color de-matting & smooth anti-aliased edges:
    1) BFS flood-fill from image borders finds ONLY exterior white/near-white background (preserving interior highlights).
    2) Soft distance-based alpha ramp on exterior boundary pixels eliminates jagged edges.
    3) White color de-matting (un-premultiplying white background color) removes ALL white fringe halos on both light & dark themes!
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    h, w, _ = arr.shape

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    min_c = np.minimum(np.minimum(r, g), b)
    max_c = np.maximum(np.maximum(r, g), b)
    sat = max_c - min_c
    # Distance from pure white (0 = pure white, higher = darker/more colorful)
    dist_white = np.sqrt((255.0 - r) ** 2 + (255.0 - g) ** 2 + (255.0 - b) ** 2)

    is_bg_candidate = (min_c >= bg_thresh) & (sat <= 26.0)

    visited = np.zeros((h, w), dtype=bool)
    q: collections.deque[tuple[int, int]] = collections.deque()

    for x in range(w):
        if is_bg_candidate[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_candidate[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_candidate[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_candidate[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_candidate[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0.0, 1.0).astype(np.float32)

    # Identify narrow exterior fringe band (1..fringe_radius pixels bordering transparent bg)
    dilated_bg = visited.copy()
    for _ in range(fringe_radius):
        nxt = dilated_bg.copy()
        nxt[1:, :] |= dilated_bg[:-1, :]
        nxt[:-1, :] |= dilated_bg[1:, :]
        nxt[:, 1:] |= dilated_bg[:, :-1]
        nxt[:, :-1] |= dilated_bg[:, 1:]
        dilated_bg = nxt

    fringe = dilated_bg & (~visited)

    # Compute smooth proportional alpha for light fringe pixels blended with white
    # Any fringe pixel whose distance from white < 95 gets soft alpha & white de-matting
    soft_band = fringe & (dist_white < 105.0)
    if np.any(soft_band):
        new_a = np.clip((dist_white[soft_band] - 16.0) / 84.0, 0.0, 1.0)
        alpha[soft_band] = new_a

    # White color de-matting on semi-transparent fringe pixels:
    # Recover foreground color F from C = a*F + (1-a)*255 => F = (C - (1-a)*255) / a
    demat_mask = fringe & (alpha > 0.04) & (alpha < 0.99)
    if np.any(demat_mask):
        a = alpha[demat_mask][:, None]
        rgb_sub = arr[demat_mask, :3]
        recovered = (rgb_sub - (1.0 - a) * 255.0) / np.maximum(a, 0.18)
        arr[demat_mask, :3] = np.clip(recovered, 0.0, 255.0)

    # Subtle 0.6px alpha smoothing ONLY on the exterior edge for silky anti-aliasing
    alpha_img = Image.fromarray(np.clip(alpha * 255.0, 0, 255).astype(np.uint8), mode="L")
    smooth_alpha = np.array(alpha_img.filter(ImageFilter.GaussianBlur(radius=0.65)), dtype=np.float32) / 255.0
    final_alpha = np.where(dilated_bg, np.minimum(alpha, smooth_alpha), alpha)
    final_alpha[final_alpha < 0.05] = 0.0

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(arr[:, :, :3], 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(final_alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def trim_and_pad(img: Image.Image, target_size: int = 512, pad_ratio: float = 0.06) -> Image.Image:
    bbox = img.getbbox()
    cropped = img.crop(bbox) if bbox else img
    cw, ch = cropped.size
    inner = int(target_size * (1.0 - 2.0 * pad_ratio))
    scale = min(inner / max(1, cw), inner / max(1, ch))
    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    canvas.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2), resized)
    return canvas


def extract_white_sheet_from_modal(shot_path: Path) -> Image.Image:
    im = Image.open(shot_path).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    is_white = (arr[:, :, 0] > 244) & (arr[:, :, 1] > 244) & (arr[:, :, 2] > 244)
    row_frac = is_white.mean(axis=1)
    col_frac = is_white.mean(axis=0)
    ys = np.where(row_frac > 0.25)[0]
    xs = np.where(col_frac > 0.25)[0]
    if len(ys) == 0 or len(xs) == 0:
        raise RuntimeError(f"Could not detect white sprite sheet inside {shot_path}")
    y0, y1 = int(ys[0]) + 4, int(ys[-1]) - 4
    x0, x1 = int(xs[0]) + 4, int(xs[-1]) - 4
    return im.crop((x0, y0, x1, y1))


def slice_grid_sheet(
    src_path: Path,
    cols: int,
    rows: int,
    outputs: list[Path],
    target_size: int = 420,
    remove_bg: bool = True,
    pad_ratio: float = 0.06,
    threshold: int = 232,
) -> None:
    img = Image.open(src_path).convert("RGBA")
    w, h = img.size
    cw = w / cols
    ch = h / rows

    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(outputs):
                break
            x0 = int(round(c * cw + cw * 0.02))
            y0 = int(round(r * ch + ch * 0.02))
            x1 = int(round((c + 1) * cw - cw * 0.02))
            y1 = int(round((r + 1) * ch - ch * 0.02))
            cell = img.crop((x0, y0, x1, y1))
            if remove_bg:
                cell = remove_white_bg_clean(cell, bg_thresh=threshold, fringe_radius=2)
            cell = trim_and_pad(cell, target_size=target_size, pad_ratio=pad_ratio)
            out_path = outputs[idx]
            out_path.parent.mkdir(parents=True, exist_ok=True)
            cell.save(out_path, format="PNG", optimize=True)
            idx += 1


def reprocess_all_existing(project_root: Path) -> None:
    brain = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9")

    # 1. Master Capybara (clean de-matted transparent PNG)
    master_src = brain / "scrollify_capybara_master_1796399062293.jpg"
    if master_src.exists():
        capy = trim_and_pad(remove_white_bg_clean(Image.open(master_src), bg_thresh=232, fringe_radius=3), target_size=512, pad_ratio=0.05)
        out = project_root / "assets" / "mascot" / "capybara_master.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        capy.save(out, format="PNG", optimize=True)

    # 2. App Icon Logo
    logo_src = brain / "scrollify_app_icon_pool_float_1796399081227.jpg"
    if logo_src.exists():
        logo_img = Image.open(logo_src).convert("RGB")
        (project_root / "assets" / "brand").mkdir(parents=True, exist_ok=True)
        logo_img.resize((512, 512), Image.Resampling.LANCZOS).save(project_root / "assets" / "brand" / "logo_app_icon.png", format="PNG", optimize=True)
        logo_img.resize((192, 192), Image.Resampling.LANCZOS).save(project_root / "assets" / "brand" / "logo_app_icon_192.png", format="PNG", optimize=True)

    # 3. 6 Capybara Poses / Moods from AI Studio
    expr_src = brain / "capy_expressions_exact.png"
    if expr_src.exists():
        outs = [
            project_root / "assets" / "mascot" / "capybara_paywall.png",
            project_root / "assets" / "moods" / "ideal.png",
            project_root / "assets" / "moods" / "good.png",
            project_root / "assets" / "moods" / "tired.png",
            project_root / "assets" / "moods" / "angry.png",
            project_root / "assets" / "moods" / "bad.png",
        ]
        slice_grid_sheet(expr_src, 3, 2, outs, target_size=420, remove_bg=True, threshold=230)

    # 4. Cards Sheet 1
    cards1 = brain / "cards_sheet_1_1796399435141.jpg"
    if cards1.exists():
        names = ["apple_coffee", "backpack", "passport_plane", "umbrella_rain", "jacket_coat", "wooden_chair", "glass_bottle", "happy_family"]
        slice_grid_sheet(cards1, 4, 2, [project_root / "assets" / "cards" / f"{n}.png" for n in names], target_size=384, remove_bg=True, threshold=232)


if __name__ == "__main__":
    reprocess_all_existing(Path(__file__).resolve().parents[1])
    print("Reprocessed all existing mascot, mood, and card assets with studio de-matting!")

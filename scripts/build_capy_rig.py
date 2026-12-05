"""
Extract pixel-exact 2D rig layers DIRECTLY from stage_2.png with cream-belly color guarding
so raised paws carry ZERO cream belly slivers, while Frame 0 & Final Frame stay 100% identical to stage_2.png.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"d:\Загрузки\scrollify google")
SRC = ROOT / "assets" / "pet" / "stages" / "stage_2.png"
OUT_DIR = ROOT / "video-studio" / "public" / "rig"
SCRATCH = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9\scratch")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SCRATCH.mkdir(parents=True, exist_ok=True)

FUR = (213, 138, 82, 255)
BELLY = (248, 220, 182, 255)
BELLY_SHADE = (242, 200, 152, 255)


def make_mask(size, draw_fn, feather=2.0):
    w, h = size
    S = 4
    m = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(m)
    draw_fn(d, S)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.array(m, dtype=np.float32) / 255.0


def extract_actual_paw(base_img: Image.Image, poly_pts, shoulder_center, shoulder_radius, feather_inner=3.0):
    w, h = base_img.size
    arr = np.array(base_img, dtype=np.float32)
    orig_a = arr[:, :, 3] / 255.0

    S = 4
    m = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(m)
    d.polygon([(x * S, y * S) for x, y in poly_pts], fill=255)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    poly_a = np.array(m, dtype=np.float32) / 255.0

    yy, xx = np.mgrid[0:h, 0:w]
    dist_sh = np.hypot(xx - shoulder_center[0], yy - shoulder_center[1])
    sh_blend = np.clip((dist_sh - shoulder_radius * 0.42) / (shoulder_radius * 0.82), 0.0, 1.0)
    soft_poly = np.array(m.filter(ImageFilter.GaussianBlur(feather_inner)), dtype=np.float32) / 255.0
    paw_mask = poly_a * sh_blend + soft_poly * (1.0 - sh_blend)

    # Cream-belly color guard: strip ANY bright cream belly pixels (G>198 & B>158) touching paw border
    r_ch, g_ch, b_ch = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    is_cream = np.clip((g_ch - 192.0) / 14.0, 0.0, 1.0) * np.clip((b_ch - 152.0) / 16.0, 0.0, 1.0)
    # Also fade out very pale edge halo where pixel is mostly cream near paw tip
    fur_keep = 1.0 - is_cream

    final_a = np.clip(orig_a * paw_mask * fur_keep, 0.0, 1.0)
    # Feather alpha cleanly by 0.6px and keep fur RGB rich near border to avoid cream fringe
    out = arr.copy()
    out[:, :, 3] = final_a * 255.0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def build_spotless_body(base_img: Image.Image) -> Image.Image:
    w, h = base_img.size
    S = 4
    W, H = w * S, h * S

    patch = Image.new("RGBA", (W, H), FUR)
    belly_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(belly_layer)
    bx, by = 204 * S, 391 * S
    rx, ry = 71 * S, 81 * S
    db.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=BELLY)

    shade_mask = Image.new("L", (W, H), 0)
    dsm = ImageDraw.Draw(shade_mask)
    dsm.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=255)
    dsm.ellipse([bx - rx - 6 * S, by - ry - 20 * S, bx + rx + 6 * S, by + ry - 18 * S], fill=0)
    belly_layer.paste(Image.new("RGBA", (W, H), BELLY_SHADE), (0, 0), shade_mask)
    belly_layer = belly_layer.rotate(6, resample=Image.Resampling.BICUBIC, center=(bx, by))
    patch.alpha_composite(belly_layer)
    patch_arr = np.array(patch.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32)

    def draw_erase(d, s):
        d.ellipse([104 * s, 308 * s, 165 * s, 412 * s], fill=255)
        d.polygon(
            [(x * s, y * s) for x, y in [
                (250, 306), (320, 306), (324, 396), (280, 412), (214, 414), (206, 378), (226, 336),
            ]],
            fill=255,
        )

    erase_m = make_mask((w, h), draw_erase, feather=2.2)

    orig_arr = np.array(base_img, dtype=np.float32)
    orig_a = orig_arr[:, :, 3] / 255.0

    xs = np.arange(w)[None, :]
    ys = np.arange(h)[:, None]
    protect_left_foot = np.clip((ys - 404.0) / 8.0, 0.0, 1.0) * np.clip((136.0 - xs) / 10.0, 0.0, 1.0)
    protect_right_foot = np.clip((ys - 404.0) / 8.0, 0.0, 1.0) * np.clip((xs - 282.0) / 10.0, 0.0, 1.0)
    keep_left_outline = np.clip((xs - 103.0) / 5.0, 0.0, 1.0)
    keep_hip_curve = np.clip((322.0 - xs) / 8.0, 0.0, 1.0)

    mask = erase_m * orig_a * (1.0 - protect_left_foot) * (1.0 - protect_right_foot) * keep_left_outline * keep_hip_curve
    m3 = mask[:, :, None]
    out_rgb = orig_arr[:, :, :3] * (1.0 - m3) + patch_arr[:, :, :3] * m3
    out_arr = np.concatenate([out_rgb, orig_arr[:, :, 3:4]], axis=2)
    return Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), "RGBA")


def rotate_around(img: Image.Image, angle_deg: float, pivot) -> Image.Image:
    return img.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, center=pivot)


def main():
    base = Image.open(SRC).convert("RGBA")
    body = build_spotless_body(base)

    # Actual left paw tightened slightly away from belly
    paw_left = extract_actual_paw(
        base,
        poly_pts=[
            (103, 322), (144, 322), (156, 366), (150, 396), (126, 400), (105, 386), (100, 354),
        ],
        shoulder_center=(123, 326),
        shoulder_radius=23,
        feather_inner=2.8,
    )

    # Actual right paw tightened around paw contour
    paw_right = extract_actual_paw(
        base,
        poly_pts=[
            (262, 308), (313, 312), (315, 352), (284, 384), (251, 395), (224, 390), (221, 368), (240, 340),
        ],
        shoulder_center=(292, 330),
        shoulder_radius=26,
        feather_inner=3.4,
    )

    body.save(OUT_DIR / "body.png")
    paw_left.save(OUT_DIR / "paw_left.png")
    paw_right.save(OUT_DIR / "paw_right.png")

    W, H = base.size
    sheet = Image.new("RGBA", (W * 2, H * 2), (245, 248, 252, 255))

    p1 = Image.new("RGBA", (W, H), (245, 248, 252, 255))
    p1.alpha_composite(base)
    sheet.paste(p1, (0, 0))

    p2 = Image.new("RGBA", (W, H), (245, 248, 252, 255))
    p2.alpha_composite(body)
    p2.alpha_composite(paw_left)
    p2.alpha_composite(paw_right)
    sheet.paste(p2, (W, 0))

    # Candidate A: Natural cheerful wave (+98 deg left, +62 deg right — both paws lifted forward/up!)
    p3 = Image.new("RGBA", (W, H), (245, 248, 252, 255))
    p3.alpha_composite(body)
    p3.alpha_composite(rotate_around(paw_left, 98, pivot=(122, 328)))
    p3.alpha_composite(rotate_around(paw_right, 64, pivot=(290, 336)))
    sheet.paste(p3, (0, H))

    # Candidate B: Symmetric wide cheer (+112 deg left, +84 deg right!)
    p4 = Image.new("RGBA", (W, H), (245, 248, 252, 255))
    p4.alpha_composite(body)
    p4.alpha_composite(rotate_around(paw_left, 112, pivot=(122, 328)))
    p4.alpha_composite(rotate_around(paw_right, 84, pivot=(290, 336)))
    sheet.paste(p4, (W, H))

    sheet.save(SCRATCH / "capy_rig_qa_v4.png")
    print("Saved v4 rig QA preview!")


if __name__ == "__main__":
    main()

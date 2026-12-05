"""Add a single soft tear drop under the sad Capybara's eye (original eye stays untouched)."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"d:\Загрузки\scrollify google")
SRC = ROOT / "assets" / "mascot" / "capybara_sad_limit.png"
SCRATCH = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9\scratch")

S = 8
im = Image.open(SRC).convert("RGBA")
w, h = im.size
layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)

OUTLINE = (78, 132, 196, 255)
FILL = (150, 203, 245, 255)
SHINE = (255, 255, 255, 235)

# Tear drop: pointed tip at the lower outer corner of the eye, round belly below it
tip = (280.0, 127.0)
cx, cy, r = 282.0, 141.0, 6.2


def drop_polygon(cx, cy, r, tip, grow=0.0):
    import math
    rr = r + grow
    pts = []
    tx, ty = tip[0], tip[1] - grow * 1.6
    ang_tip = math.atan2(ty - cy, tx - cx)
    # tangent points from tip to circle
    dist = math.hypot(tx - cx, ty - cy)
    half = math.acos(min(1.0, rr / dist))
    a0, a1 = ang_tip + half, ang_tip - half + 2 * math.pi
    n = 60
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append(((cx + rr * math.cos(a)) * S, (cy + rr * math.sin(a)) * S))
    pts.append((tx * S, ty * S))
    return pts


d.polygon(drop_polygon(cx, cy, r, tip, grow=1.5), fill=OUTLINE)
d.polygon(drop_polygon(cx, cy, r, tip), fill=FILL)
# small highlight
d.ellipse([(cx - 3.4) * S, (cy - 2.6) * S, (cx - 0.6) * S, (cy + 0.6) * S], fill=SHINE)

layer = layer.resize((w, h), Image.Resampling.LANCZOS)
out = im.copy()
out.alpha_composite(layer)
out.save(SRC)

prev = Image.new("RGBA", (w, h), (245, 248, 252, 255))
prev.alpha_composite(out)
prev.save(SCRATCH / "sad_tear.png")
prev.crop((220, 70, 330, 180)).resize((440, 440), Image.Resampling.LANCZOS).save(SCRATCH / "sad_tear_zoom.png")
print("ok")

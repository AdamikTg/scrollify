"""Generate 19 crisp 256x256 8x-supersampled flat-vector PNG topic icons for Scrollify.

Visual style matches Scrollify Tab Bar cartoon icons (`CARTOON_TAB_SVGS` & `tab_*.png`):
clean borderless/softly-layered geometric shapes, harmonious #557DB5 Cobalt, #F08A24 Yuzu,
#34B369 Emerald, warm cream #FFF7EB, and soft coral accents on pure transparent background.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "topics"

# High-res canvas for 8x supersampling -> razor-sharp anti-aliased 256x256 PNGs
S = 1024
FINAL = 256

# Palette harmonizing with Scrollify DESIGN.md + Tab Bar
COBALT = (85, 125, 181, 255)
COBALT_DARK = (54, 84, 127, 255)
COBALT_LIGHT = (146, 184, 232, 255)
COBALT_PALE = (213, 228, 247, 255)
YUZU = (240, 138, 36, 255)
YUZU_LIGHT = (255, 190, 92, 255)
YUZU_DARK = (209, 123, 34, 255)
EMERALD = (52, 179, 105, 255)
EMERALD_DARK = (36, 138, 79, 255)
EMERALD_LIGHT = (118, 217, 157, 255)
CORAL = (242, 133, 109, 255)
CORAL_DARK = (212, 95, 72, 255)
CREAM = (255, 247, 235, 255)
WHITE = (255, 255, 255, 255)
INK = (43, 30, 23, 255)
WARM_BROWN = (163, 106, 62, 255)
CARAMEL = (200, 132, 78, 255)
PEACH = (246, 223, 192, 255)
GOLD = (245, 211, 118, 255)
VIOLET = (132, 112, 212, 255)
VIOLET_LIGHT = (182, 168, 240, 255)


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def save_icon(img: Image.Image, name: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = img.resize((FINAL, FINAL), Image.Resampling.LANCZOS)
    out.save(OUT_DIR / f"{name}.png", format="PNG", optimize=True)


def circle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, outline=None, width=0):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline, width=width)


def round_rect(d: ImageDraw.ImageDraw, box, r: float, fill, outline=None, width=0):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def load_font(size: int):
    candidates = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def draw_heart(d: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill):
    r = size * 0.28
    circle(d, cx - r * 0.85, cy - r * 0.25, r, fill)
    circle(d, cx + r * 0.85, cy - r * 0.25, r, fill)
    d.polygon(
        [
            (cx - size * 0.50, cy - r * 0.05),
            (cx + size * 0.50, cy - r * 0.05),
            (cx, cy + size * 0.58),
        ],
        fill=fill,
    )


def build_family() -> Image.Image:
    im, d = new_canvas()
    # Two stylized cozy characters + floating heart
    # Left bigger person (Cobalt)
    circle(d, 380, 390, 120, COBALT)
    round_rect(d, (215, 530, 545, 835), 145, COBALT)
    # Right person (Yuzu)
    circle(d, 665, 430, 102, YUZU)
    round_rect(d, (515, 555, 815, 835), 130, YUZU)
    # Warm foreground child circle (Emerald)
    circle(d, 515, 545, 86, EMERALD)
    round_rect(d, (395, 650, 635, 860), 105, EMERALD)
    # Heart above
    draw_heart(d, 520, 235, 180, CORAL)
    return im


def build_appearance() -> Image.Image:
    im, d = new_canvas()
    # Cheerful face in circle + cozy glasses highlight
    circle(d, 512, 520, 310, PEACH)
    # Hair swoop
    d.chord((200, 185, 824, 520), 180, 360, fill=COBALT_DARK)
    circle(d, 405, 480, 28, INK)
    circle(d, 619, 480, 28, INK)
    # Stylish cobalt glasses
    circle(d, 405, 485, 76, None, outline=COBALT, width=26)
    circle(d, 619, 485, 76, None, outline=COBALT, width=26)
    d.line((481, 482, 543, 482), fill=COBALT, width=26)
    # Rosy cheeks & smile
    d.ellipse((300, 550, 375, 595), fill=CORAL)
    d.ellipse((649, 550, 724, 595), fill=CORAL)
    d.arc((430, 555, 594, 675), 15, 165, fill=INK, width=24)
    return im


def build_daily_life() -> Image.Image:
    im, d = new_canvas()
    # Sun & cozy steaming alarm/cup morning routine icon
    circle(d, 700, 290, 125, YUZU_LIGHT)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        x1 = 700 + math.cos(rad) * 155
        y1 = 290 + math.sin(rad) * 155
        x2 = 700 + math.cos(rad) * 198
        y2 = 290 + math.sin(rad) * 198
        d.line((x1, y1, x2, y2), fill=YUZU, width=26)
    # Foreground alarm clock in Cobalt + white face
    circle(d, 460, 580, 245, COBALT)
    circle(d, 460, 580, 185, WHITE)
    d.line((460, 580, 460, 455), fill=COBALT_DARK, width=28)
    d.line((460, 580, 560, 625), fill=YUZU, width=26)
    circle(d, 460, 580, 22, COBALT_DARK)
    return im


def build_food() -> Image.Image:
    im, d = new_canvas()
    # Bright crisp apple + citrus slice
    # Orange / Yuzu slice behind right
    circle(d, 650, 440, 195, YUZU)
    circle(d, 650, 440, 155, YUZU_LIGHT)
    # Apple foreground left
    circle(d, 415, 575, 190, CORAL)
    circle(d, 495, 575, 190, CORAL)
    circle(d, 385, 510, 44, (255, 195, 180, 210))
    # Stem & leaf
    round_rect(d, (435, 300, 472, 415), 18, WARM_BROWN)
    d.polygon([(462, 345), (565, 255), (600, 325), (500, 385)], fill=EMERALD)
    return im


def build_travel() -> Image.Image:
    im, d = new_canvas()
    # Blue globe + crisp diagonal paper/jet airplane
    circle(d, 480, 550, 265, COBALT_LIGHT)
    d.chord((215, 285, 745, 815), 110, 280, fill=COBALT)
    # Continents in emerald
    round_rect(d, (330, 430, 465, 575), 58, EMERALD)
    round_rect(d, (515, 495, 675, 650), 68, EMERALD)
    # Airplane top-right
    d.polygon([(440, 420), (835, 225), (665, 575), (575, 455)], fill=WHITE)
    d.polygon([(575, 455), (835, 225), (605, 505)], fill=YUZU)
    return im


def build_grammar() -> Image.Image:
    im, d = new_canvas()
    # Open colorful storybook + magic sparkle bookmark
    round_rect(d, (165, 285, 860, 770), 68, COBALT_DARK)
    round_rect(d, (195, 250, 505, 725), 52, CREAM)
    round_rect(d, (520, 250, 830, 725), 52, WHITE)
    # Text lines
    for y, w in [(355, 190), (435, 220), (515, 170)]:
        round_rect(d, (245, y, 245 + w, y + 32), 16, COBALT_LIGHT)
    for y, col in [(355, YUZU), (435, EMERALD), (515, COBALT)]:
        round_rect(d, (570, y, 765, y + 32), 16, col)
    # Bookmark ribbon
    d.polygon([(690, 250), (765, 250), (765, 415), (727, 375), (690, 415)], fill=YUZU)
    return im


def build_friends() -> Image.Image:
    im, d = new_canvas()
    # Two chat bubbles + cheerful stars
    round_rect(d, (165, 240, 625, 565), 110, COBALT)
    d.polygon([(250, 540), (350, 540), (235, 645)], fill=COBALT)
    round_rect(d, (415, 445, 860, 755), 110, YUZU)
    d.polygon([(690, 735), (785, 735), (805, 835)], fill=YUZU)
    # Three dots inside bubbles
    for cx in (320, 395, 470):
        circle(d, cx, 405, 28, WHITE)
    for cx in (565, 640, 715):
        circle(d, cx, 600, 28, CREAM)
    return im


def build_personality() -> Image.Image:
    im, d = new_canvas()
    # Bright 5-point star + warm inner glow
    pts = []
    for i in range(10):
        r = 340 if i % 2 == 0 else 155
        ang = math.radians(-90 + i * 36)
        pts.append((512 + math.cos(ang) * r, 525 + math.sin(ang) * r))
    d.polygon(pts, fill=YUZU)
    circle(d, 512, 525, 115, YUZU_LIGHT)
    # Cute cheerful face on star
    circle(d, 470, 505, 19, INK)
    circle(d, 554, 505, 19, INK)
    d.arc((472, 520, 552, 585), 15, 165, fill=INK, width=20)
    return im


def build_clothing() -> Image.Image:
    im, d = new_canvas()
    # Clean t-shirt / sweater in Cobalt with Yuzu stripe & collar
    d.polygon(
        [
            (325, 240), (425, 220), (512, 275), (599, 220), (699, 240),
            (865, 405), (765, 525), (690, 465), (690, 800), (334, 800),
            (334, 465), (259, 525), (159, 405),
        ],
        fill=COBALT,
    )
    round_rect(d, (334, 480, 690, 565), 12, YUZU)
    d.arc((420, 190, 604, 320), 0, 180, fill=CREAM, width=32)
    return im


def build_objects() -> Image.Image:
    im, d = new_canvas()
    # Backpack / schoolbag icon
    round_rect(d, (410, 175, 614, 300), 65, None, outline=COBALT_DARK, width=42)
    round_rect(d, (250, 260, 774, 825), 135, COBALT)
    round_rect(d, (250, 260, 774, 540), 135, COBALT_LIGHT)
    round_rect(d, (335, 535, 689, 755), 68, YUZU)
    round_rect(d, (450, 485, 574, 575), 24, GOLD)
    return im


def build_materials() -> Image.Image:
    im, d = new_canvas()
    # Layered geometric building blocks / texture cubes (Wood / Glass / Steel vibe)
    round_rect(d, (220, 440, 505, 765), 62, CARAMEL)
    round_rect(d, (520, 440, 805, 765), 62, COBALT)
    round_rect(d, (370, 210, 655, 520), 62, EMERALD)
    circle(d, 512, 365, 54, CREAM)
    return im


def build_cafe() -> Image.Image:
    im, d = new_canvas()
    # Cozy coffee cup & croissant accent
    # Steam wisps
    for x in (400, 505, 610):
        d.arc((x - 32, 180, x + 32, 330), 210, 40, fill=COBALT_LIGHT, width=26)
    # Saucer
    round_rect(d, (195, 735, 775, 815), 40, COBALT_PALE)
    # Handle
    circle(d, 740, 530, 105, None, outline=COBALT, width=46)
    # Cup
    d.pieslice((235, 345, 735, 765), 0, 180, fill=COBALT)
    round_rect(d, (235, 365, 735, 580), 40, COBALT)
    round_rect(d, (305, 455, 665, 540), 34, YUZU)
    return im


def build_transport() -> Image.Image:
    im, d = new_canvas()
    # Cute rounded city bus / car
    round_rect(d, (195, 250, 830, 710), 115, YUZU)
    round_rect(d, (265, 325, 760, 505), 55, COBALT_PALE)
    round_rect(d, (498, 325, 526, 505), 8, YUZU)
    circle(d, 315, 600, 44, CREAM)
    circle(d, 710, 600, 44, CREAM)
    round_rect(d, (275, 695, 375, 795), 36, COBALT_DARK)
    round_rect(d, (650, 695, 750, 795), 36, COBALT_DARK)
    return im


def build_hotel() -> Image.Image:
    im, d = new_canvas()
    # Travel suitcase with cozy sticker badges
    round_rect(d, (405, 180, 619, 315), 38, None, outline=COBALT_DARK, width=40)
    round_rect(d, (220, 295, 804, 785), 105, COBALT)
    round_rect(d, (335, 295, 395, 785), 14, YUZU)
    round_rect(d, (629, 295, 689, 785), 14, YUZU)
    circle(d, 512, 540, 82, EMERALD)
    circle(d, 512, 540, 38, WHITE)
    round_rect(d, (290, 765, 355, 845), 24, INK)
    round_rect(d, (669, 765, 734, 845), 24, INK)
    return im


def build_clock_grammar() -> Image.Image:
    im, d = new_canvas()
    # Time & Tenses hourglass + rotating arrow accent
    circle(d, 512, 512, 315, COBALT_PALE)
    circle(d, 512, 512, 245, COBALT)
    circle(d, 512, 512, 195, WHITE)
    d.line((512, 512, 512, 375), fill=COBALT_DARK, width=30)
    d.line((512, 512, 625, 575), fill=EMERALD, width=30)
    circle(d, 512, 512, 24, YUZU)
    # Rewind / tense arrow pill at top right
    circle(d, 745, 290, 78, YUZU)
    d.polygon([(715, 290), (775, 250), (775, 330)], fill=WHITE)
    return im


def build_sparkles() -> Image.Image:
    im, d = new_canvas()
    # Magic modal wand / 4-point sparkles
    def star4(cx, cy, r, col):
        d.polygon(
            [
                (cx, cy - r), (cx + r * 0.30, cy - r * 0.30),
                (cx + r, cy), (cx + r * 0.30, cy + r * 0.30),
                (cx, cy + r), (cx - r * 0.30, cy + r * 0.30),
                (cx - r, cy), (cx - r * 0.30, cy - r * 0.30),
            ],
            fill=col,
        )
    star4(460, 535, 265, VIOLET)
    star4(735, 305, 130, YUZU)
    star4(275, 295, 95, COBALT_LIGHT)
    circle(d, 715, 715, 52, EMERALD)
    return im


def _text_badge(bg_main, bg_top, label: str, label_color=WHITE) -> Image.Image:
    im, d = new_canvas()
    round_rect(d, (185, 210, 839, 835), 175, COBALT_DARK if bg_main == COBALT else YUZU_DARK if bg_main == YUZU else EMERALD_DARK)
    round_rect(d, (185, 180, 839, 795), 175, bg_main)
    round_rect(d, (235, 230, 789, 745), 135, bg_top)
    font = load_font(310 if len(label) <= 2 else 230)
    bbox = d.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = 512 - tw / 2 - bbox[0]
    ty = 486 - th / 2 - bbox[1]
    d.text((tx, ty), label, font=font, fill=label_color)
    return im


def build_cyrillic() -> Image.Image:
    return _text_badge(COBALT, COBALT_LIGHT, "АБ", WHITE)


def build_gender() -> Image.Image:
    im, d = new_canvas()
    # Three interlocking harmony cards/dots representing Masculine/Feminine/Neuter
    circle(d, 355, 430, 185, COBALT)
    circle(d, 669, 430, 185, CORAL)
    circle(d, 512, 650, 185, YUZU)
    font = load_font(120)
    for (cx, cy, ch) in [(355, 430, "М"), (669, 430, "Ж"), (512, 650, "С")]:
        bbox = d.textbbox((0, 0), ch, font=font)
        d.text((cx - (bbox[2] - bbox[0]) / 2 - bbox[0], cy - (bbox[3] - bbox[1]) / 2 - bbox[1]), ch, font=font, fill=WHITE)
    return im


def build_cases() -> Image.Image:
    im, d = new_canvas()
    # 6 puzzle tiles arranged in a tidy colorful wheel (Russian 6 cases)
    round_rect(d, (190, 215, 834, 810), 150, COBALT_PALE)
    colors = [COBALT, YUZU, EMERALD, CORAL, VIOLET, COBALT_DARK]
    coords = [(265, 285), (442, 285), (619, 285), (265, 515), (442, 515), (619, 515)]
    for (x, y), col in zip(coords, colors):
        round_rect(d, (x, y, x + 140, y + 190), 42, col)
        circle(d, x + 70, y + 64, 24, WHITE)
    return im


BUILDERS = {
    "family": build_family,
    "appearance": build_appearance,
    "daily_life": build_daily_life,
    "food": build_food,
    "travel": build_travel,
    "grammar": build_grammar,
    "friends": build_friends,
    "personality": build_personality,
    "clothing": build_clothing,
    "objects": build_objects,
    "materials": build_materials,
    "cafe": build_cafe,
    "transport": build_transport,
    "hotel": build_hotel,
    "clock_grammar": build_clock_grammar,
    "sparkles": build_sparkles,
    "cyrillic": build_cyrillic,
    "gender": build_gender,
    "cases": build_cases,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in BUILDERS.items():
        img = fn()
        save_icon(img, name)
        print(f"Saved {name}.png")

    # Build a crisp contact sheet in scratch for visual verification
    cols = 5
    rows = (len(BUILDERS) + cols - 1) // cols
    cell = 180
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (245, 248, 252, 255))
    for i, name in enumerate(BUILDERS):
        icon = Image.open(OUT_DIR / f"{name}.png").convert("RGBA").resize((132, 132), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(icon, (c * cell + 24, r * cell + 24), icon)
    scratch = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    sheet.save(scratch / "topics_contact_sheet.png")
    print(f"Contact sheet saved to {scratch / 'topics_contact_sheet.png'}")


if __name__ == "__main__":
    main()

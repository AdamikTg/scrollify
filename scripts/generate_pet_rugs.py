"""
High-craft perspective Rug Generator for Scrollify's Capybara Pet.
Generates 6 cohesive, unified-perspective, transparent-background 720x340 PNG rugs
matching the Duolingo / Scrollify storybook illustration aesthetic:
  1. rug_sunny_yellow.png      — Warm sunny golden woven rug with tassels
  2. rug_tangerine_orange.png  — Cozy tangerine woven rug with cream trim & tassels
  3. rug_sky_cloud.png         — Scrollify sky-blue woven rug with soft stripes & tassels
  4. rug_pastel_rainbow.png    — Cheerful rainbow-striped woven rug with tassels
  5. rug_starry_meadow.png     — Fresh meadow-green daisy & star patterned rug
  6. rug_city_roads.png        — Iconic childhood City Road Playmat (roads, roundabouts,
                                 houses, football pitch, pond, parking, toy cars!)

Every rug is drawn flat in crisp 2x supersampled SVG (1440x860) and projected through
the EXACT SAME mathematical perspective homography + 3D front carpet thickness + stitched
binding rim + soft floor shadow so all 6 rugs share 100% identical angle, scale, and edges.
"""
from __future__ import annotations

import asyncio
import io
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.async_api import async_playwright

ROOT = Path(r"d:\Загрузки\scrollify google")
RUGS_DIR = ROOT / "assets" / "pet" / "rugs"
RUGS_DIR.mkdir(parents=True, exist_ok=True)

FLAT_W, FLAT_H = 1200, 720
OUT_W, OUT_H = 720, 340
SS = 2  # 2x supersample for ultra-crisp antialiased downsampling


def _wrap_flat(inner: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{FLAT_W}" height="{FLAT_H}" viewBox="0 0 {FLAT_W} {FLAT_H}" fill="none">
{inner}
</svg>"""


# ---------------------------------------------------------------------------
# 1. Sunny Yellow Rug (flat top texture)
# ---------------------------------------------------------------------------
FLAT_SUNNY_YELLOW = _wrap_flat("""
  <defs>
    <linearGradient id="syBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFE066"/>
      <stop offset="55%" stop-color="#FFD13B"/>
      <stop offset="100%" stop-color="#F7BC1E"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1200" height="720" rx="68" fill="url(#syBg)"/>
  <!-- Subtle horizontal woven bands -->
  <g fill="#FFFFFF" opacity="0.16">
    <rect x="44" y="92" width="1112" height="28" rx="14"/>
    <rect x="44" y="210" width="1112" height="22" rx="11"/>
    <rect x="44" y="486" width="1112" height="22" rx="11"/>
    <rect x="44" y="594" width="1112" height="28" rx="14"/>
  </g>
  <g fill="#D98A0B" opacity="0.16">
    <rect x="44" y="138" width="1112" height="14" rx="7"/>
    <rect x="44" y="556" width="1112" height="14" rx="7"/>
  </g>
  <!-- Crisp cream decorative inner woven frame -->
  <rect x="52" y="52" width="1096" height="616" rx="44" fill="none" stroke="#FFF6D6" stroke-width="18"/>
  <rect x="84" y="84" width="1032" height="552" rx="30" fill="none" stroke="#C97E0A" stroke-width="6" stroke-dasharray="22 18" opacity="0.45"/>
  <!-- Cute woven sun-diamond accents at front corners -->
  <g fill="#FFF5CC" stroke="#C97E0A" stroke-width="5">
    <path d="M168 552 L192 522 L216 552 L192 582 Z"/>
    <path d="M984 552 L1008 522 L1032 552 L1008 582 Z"/>
    <path d="M576 558 L600 526 L624 558 L600 590 Z"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 2. Tangerine Orange Rug (flat top texture)
# ---------------------------------------------------------------------------
FLAT_TANGERINE_ORANGE = _wrap_flat("""
  <defs>
    <linearGradient id="toBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFA94D"/>
      <stop offset="55%" stop-color="#F78B2C"/>
      <stop offset="100%" stop-color="#E67317"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1200" height="720" rx="68" fill="url(#toBg)"/>
  <!-- Cozy woven chevron accent bands at left & right edges -->
  <g stroke="#FFE8CC" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity="0.72">
    <polyline points="116,120 156,160 116,200 156,240 116,280 156,320 116,360 156,400 116,440 156,480 116,520 156,560 116,600"/>
    <polyline points="1084,120 1044,160 1084,200 1044,240 1084,280 1044,320 1084,360 1044,400 1084,440 1044,480 1084,520 1044,560 1084,600"/>
  </g>
  <!-- Warm woven border -->
  <rect x="46" y="46" width="1108" height="628" rx="46" fill="none" stroke="#FFF2E0" stroke-width="18"/>
  <rect x="78" y="78" width="1044" height="564" rx="32" fill="none" stroke="#9E4208" stroke-width="6" stroke-dasharray="20 16" opacity="0.40"/>
  <!-- Cute woven tangerine slice emblem along front apron -->
  <g transform="translate(600 572)">
    <ellipse cx="0" cy="0" rx="92" ry="36" fill="#FFF3E0" stroke="#A6480C" stroke-width="6"/>
    <ellipse cx="0" cy="0" rx="70" ry="24" fill="#FFA940"/>
    <line x1="-68" y1="0" x2="68" y2="0" stroke="#FFF3E0" stroke-width="6"/>
    <line x1="0" y1="-24" x2="0" y2="24" stroke="#FFF3E0" stroke-width="6"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 3. Sky Cloud Rug (Scrollify signature blue cozy rug)
# ---------------------------------------------------------------------------
FLAT_SKY_CLOUD = _wrap_flat("""
  <defs>
    <linearGradient id="skBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#87BDF7"/>
      <stop offset="55%" stop-color="#6199DB"/>
      <stop offset="100%" stop-color="#4A7EC2"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1200" height="720" rx="68" fill="url(#skBg)"/>
  <!-- Soft cream & pale sky woven stripes -->
  <rect x="0" y="106" width="1200" height="36" fill="#E8F4FF" opacity="0.72"/>
  <rect x="0" y="156" width="1200" height="16" fill="#325A94" opacity="0.28"/>
  <rect x="0" y="544" width="1200" height="16" fill="#325A94" opacity="0.28"/>
  <rect x="0" y="574" width="1200" height="38" fill="#E8F4FF" opacity="0.76"/>
  <!-- Cute puffy woven clouds along left, right, and front apron (cleanly inside border!) -->
  <g fill="#FFFFFF" opacity="0.90">
    <path d="M132 426 C132 402 152 384 178 386 C188 364 218 362 234 380 C258 380 274 398 274 422 C274 440 258 452 236 452 L162 452 C142 452 132 440 132 426 Z"/>
    <path d="M926 426 C926 402 946 384 972 386 C982 364 1012 362 1028 380 C1052 380 1068 398 1068 422 C1068 440 1052 452 1030 452 L956 452 C936 452 926 440 926 426 Z"/>
    <path d="M518 498 C518 476 538 462 562 464 C574 444 606 442 622 460 C648 460 666 476 666 498 C666 516 648 526 624 526 L548 526 C530 526 518 516 518 498 Z"/>
  </g>
  <!-- Stitched border -->
  <rect x="44" y="44" width="1112" height="632" rx="46" fill="none" stroke="#FFFFFF" stroke-width="14" opacity="0.85"/>
  <rect x="70" y="70" width="1060" height="580" rx="34" fill="none" stroke="#284B7D" stroke-width="5" stroke-dasharray="20 16" opacity="0.38"/>
""")


# ---------------------------------------------------------------------------
# 4. Rainbow Stripe Rug (Duolingo joyful decorated woven rug)
# ---------------------------------------------------------------------------
FLAT_PASTEL_RAINBOW = _wrap_flat("""
  <rect x="0" y="0" width="1200" height="720" rx="68" fill="#FFF8EE"/>
  <!-- Vibrant Duolingo-palette woven horizontal stripes -->
  <rect x="0" y="42" width="1200" height="92" fill="#FF7676"/>
  <rect x="0" y="134" width="1200" height="22" fill="#FFF8EE"/>
  <rect x="0" y="156" width="1200" height="94" fill="#FFAE34"/>
  <rect x="0" y="250" width="1200" height="22" fill="#FFF8EE"/>
  <rect x="0" y="272" width="1200" height="94" fill="#FFE047"/>
  <rect x="0" y="366" width="1200" height="22" fill="#FFF8EE"/>
  <rect x="0" y="388" width="1200" height="96" fill="#6CD420"/>
  <rect x="0" y="484" width="1200" height="22" fill="#FFF8EE"/>
  <rect x="0" y="506" width="1200" height="96" fill="#3ABDF7"/>
  <rect x="0" y="602" width="1200" height="20" fill="#FFF8EE"/>
  <rect x="0" y="622" width="1200" height="70" fill="#B575F0"/>

  <!-- Subtle diagonal knit texture lines -->
  <g stroke="#FFFFFF" stroke-width="6" opacity="0.22" stroke-dasharray="14 22">
    <line x1="60" y1="88" x2="1140" y2="88"/>
    <line x1="60" y1="204" x2="1140" y2="204"/>
    <line x1="60" y1="320" x2="1140" y2="320"/>
    <line x1="60" y1="436" x2="1140" y2="436"/>
    <line x1="60" y1="554" x2="1140" y2="554"/>
    <line x1="60" y1="654" x2="1140" y2="654"/>
  </g>
  <!-- Crisp cream braided frame -->
  <rect x="38" y="38" width="1124" height="644" rx="48" fill="none" stroke="#FFF9F0" stroke-width="24"/>
  <rect x="38" y="38" width="1124" height="644" rx="48" fill="none" stroke="#7A5230" stroke-width="6" stroke-dasharray="18 16" opacity="0.34"/>
""")


# ---------------------------------------------------------------------------
# 5. Daisy Meadow Rug (Decorated floral storybook rug)
# ---------------------------------------------------------------------------
def _daisy(cx: int, cy: int, scale: float = 1.0) -> str:
    petals = []
    for i in range(6):
        ang = i * 60
        rad = math.radians(ang)
        px = cx + math.cos(rad) * 24 * scale
        py = cy + math.sin(rad) * 24 * scale
        petals.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{16*scale:.1f}" ry="{12*scale:.1f}" transform="rotate({ang} {px:.1f} {py:.1f})" fill="#FFFFFF" stroke="#4D8028" stroke-width="3.5"/>')
    return (
        f'<g>'
        + "".join(petals)
        + f'<circle cx="{cx}" cy="{cy}" r="{13*scale:.1f}" fill="#FFD43B" stroke="#B5750E" stroke-width="3.5"/>'
        + f'</g>'
    )


FLAT_STARRY_MEADOW = _wrap_flat(f"""
  <defs>
    <linearGradient id="mdBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#9BE364"/>
      <stop offset="55%" stop-color="#7BCE40"/>
      <stop offset="100%" stop-color="#5EB528"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1200" height="720" rx="68" fill="url(#mdBg)"/>
  <!-- Soft organic meadow patches -->
  <ellipse cx="260" cy="480" rx="180" ry="110" fill="#A9EA75" opacity="0.55"/>
  <ellipse cx="940" cy="470" rx="190" ry="115" fill="#A9EA75" opacity="0.55"/>
  <ellipse cx="600" cy="600" rx="260" ry="85" fill="#9AE064" opacity="0.50"/>
  <!-- Cute woven clover leaves & tufts -->
  <g stroke="#3F7E1B" stroke-width="6" stroke-linecap="round" opacity="0.45">
    <path d="M360 560 L352 536 M360 560 L368 538"/>
    <path d="M840 558 L832 534 M840 558 L848 536"/>
    <path d="M210 260 L204 240 M210 260 L218 242"/>
    <path d="M980 260 L974 240 M980 260 L988 242"/>
  </g>
  <!-- Crisp cream scalloped/stitched border -->
  <rect x="44" y="44" width="1112" height="632" rx="46" fill="none" stroke="#FFF9E6" stroke-width="20"/>
  <rect x="74" y="74" width="1052" height="572" rx="34" fill="none" stroke="#3B7A18" stroke-width="6" stroke-dasharray="22 18" opacity="0.42"/>
  <!-- Charming daisies framing the sides & front apron (fully visible around the capybara!) -->
  {_daisy(168, 184, 1.05)}
  {_daisy(1028, 184, 1.05)}
  {_daisy(156, 420, 1.15)}
  {_daisy(1042, 420, 1.15)}
  {_daisy(240, 578, 1.2)}
  {_daisy(470, 594, 1.05)}
  {_daisy(730, 594, 1.05)}
  {_daisy(960, 578, 1.2)}
  <!-- Tiny yellow stars between flowers -->
  <g fill="#FFF2A6" stroke="#B87A14" stroke-width="3">
    <circle cx="600" cy="596" r="10"/>
    <circle cx="354" cy="602" r="8"/>
    <circle cx="846" cy="602" r="8"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 6. ICONIC CHILDHOOD CITY ROAD PLAYMAT (rug_city_roads)
# Directly inspired by the user's nostalgic road rug photo:
# - Winding light-gray asphalt roads, crisp roundabouts, dashed lanes, zebras!
# - Lush meadow green lawns & cute rounded trees
# - Miniature football pitch (футбольное поле) with crisp white lines
# - Sparkling sky-blue river/pond with bridge
# - Cozy red-roof & blue-roof houses, parking bays ("P"), and tiny colorful cars!
# Designed so all landmarks shine brightly on the LEFT, RIGHT, and FRONT APRON
# right around & in front of the Capybara!
# ---------------------------------------------------------------------------
def _tree(cx: int, cy: int, r: int = 24) -> str:
    return f"""<g>
      <circle cx="{cx+4}" cy="{cy+6}" r="{r}" fill="#3E7C25" opacity="0.35"/>
      <circle cx="{cx}" cy="{cy}" r="{r}" fill="#48A832" stroke="#2B661C" stroke-width="5"/>
      <circle cx="{cx - r*0.28:.1f}" cy="{cy - r*0.26:.1f}" r="{r*0.42:.1f}" fill="#7BE055" opacity="0.72"/>
    </g>"""


def _house(x: int, y: int, roof: str = "#E84B4B", wall: str = "#FFF5E4", w: int = 86, h: int = 62) -> str:
    return f"""<g transform="translate({x} {y})">
      <rect x="6" y="8" width="{w}" height="{h}" rx="10" fill="#2A541C" opacity="0.25"/>
      <rect x="0" y="0" width="{w}" height="{h}" rx="10" fill="{wall}" stroke="#4E3524" stroke-width="6"/>
      <path d="M-4 32 L{w//2} -6 L{w+4} 32 Z" fill="{roof}" stroke="#4E3524" stroke-width="6" stroke-linejoin="round"/>
      <rect x="{w//2 - 26}" y="34" width="18" height="18" rx="4" fill="#8CD6FF" stroke="#4E3524" stroke-width="4"/>
      <rect x="{w//2 + 8}" y="34" width="18" height="18" rx="4" fill="#8CD6FF" stroke="#4E3524" stroke-width="4"/>
    </g>"""


def _toy_car(cx: int, cy: int, color: str, angle: float = 0) -> str:
    return f"""<g transform="translate({cx} {cy}) rotate({angle})">
      <rect x="-24" y="-14" width="48" height="28" rx="11" fill="{color}" stroke="#2F2A36" stroke-width="5"/>
      <rect x="-10" y="-10" width="22" height="20" rx="6" fill="#CFEFFF" stroke="#2F2A36" stroke-width="4"/>
      <circle cx="19" cy="-8" r="3" fill="#FFF3A1"/>
      <circle cx="19" cy="8" r="3" fill="#FFF3A1"/>
    </g>"""


FLAT_CITY_ROADS = _wrap_flat(f"""
  <!-- Lush meadow green playmat base -->
  <rect x="0" y="0" width="1200" height="720" rx="62" fill="#88CE5A"/>
  <!-- Soft lighter park grass clearings -->
  <ellipse cx="600" cy="285" rx="230" ry="118" fill="#9BDD6C"/>
  <ellipse cx="195" cy="310" rx="75" ry="110" fill="#98DB69" opacity="0.6"/>
  <ellipse cx="985" cy="295" rx="85" ry="115" fill="#98DB69" opacity="0.6"/>

  <!-- Classic childhood playmat sandy-yellow park path inside central park -->
  <path d="M350 296 C410 250 490 256 540 302" stroke="#F4DE96" stroke-width="26" stroke-linecap="round" fill="none"/>
  <path d="M350 296 C410 250 490 256 540 302" stroke="#D9BA64" stroke-width="26" stroke-linecap="round" fill="none" opacity="0.25"/>

  <!-- Miniature Football Pitch (футбольное поле — right grass block, zero overlap!) -->
  <g transform="translate(932 192)">
    <rect x="0" y="0" width="114" height="196" rx="12" fill="#5CB838" stroke="#FFFFFF" stroke-width="6"/>
    <line x1="2" y1="98" x2="112" y2="98" stroke="#FFFFFF" stroke-width="4.5"/>
    <circle cx="57" cy="98" r="22" fill="none" stroke="#FFFFFF" stroke-width="4.5"/>
    <circle cx="57" cy="98" r="4" fill="#FFFFFF"/>
    <rect x="28" y="2" width="58" height="28" fill="none" stroke="#FFFFFF" stroke-width="4.5"/>
    <rect x="28" y="166" width="58" height="28" fill="none" stroke="#FFFFFF" stroke-width="4.5"/>
  </g>

  <!-- ROAD NETWORK: Dark Curb Base (outer city loop + inner cross-boulevard + 2 vertical connectors) -->
  <g stroke="#7C8999" stroke-width="82" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <!-- Outer city ring loop -->
    <path d="M168 106 C360 88 840 88 1032 106 C1094 114 1112 180 1106 340 C1100 500 1084 606 986 626 C820 650 380 650 214 626 C116 606 100 500 94 340 C88 180 106 114 168 106 Z"/>
    <!-- Middle boulevard connecting Left Roundabout (272,444) -> Right Roundabout (888,444) -->
    <path d="M272 444 C450 412 710 412 888 444"/>
    <!-- Vertical inner boulevards -->
    <path d="M272 444 C264 330 264 210 278 100"/>
    <path d="M888 444 C884 330 882 210 886 100"/>
    <!-- Short connector down from roundabouts to bottom avenue -->
    <path d="M272 444 L254 626"/>
    <path d="M888 444 L908 626"/>
  </g>

  <!-- ROAD NETWORK: Clean Light Gray Asphalt -->
  <g stroke="#DDE4EC" stroke-width="66" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M168 106 C360 88 840 88 1032 106 C1094 114 1112 180 1106 340 C1100 500 1084 606 986 626 C820 650 380 650 214 626 C116 606 100 500 94 340 C88 180 106 114 168 106 Z"/>
    <path d="M272 444 C450 412 710 412 888 444"/>
    <path d="M272 444 C264 330 264 210 278 100"/>
    <path d="M888 444 C884 330 882 210 886 100"/>
    <path d="M272 444 L254 626"/>
    <path d="M888 444 L908 626"/>
  </g>

  <!-- ROAD NETWORK: Crisp White Dashed Centerlines -->
  <g stroke="#FFFFFF" stroke-width="5.5" stroke-dasharray="20 18" stroke-linecap="round" fill="none" opacity="0.94">
    <path d="M168 106 C360 88 840 88 1032 106 C1094 114 1112 180 1106 340 C1100 500 1084 606 986 626 C820 650 380 650 214 626 C116 606 100 500 94 340 C88 180 106 114 168 106 Z"/>
    <path d="M272 444 C450 412 710 412 888 444"/>
    <path d="M272 444 C264 330 264 210 278 100"/>
    <path d="M888 444 C884 330 882 210 886 100"/>
    <path d="M272 444 L254 626"/>
    <path d="M888 444 L908 626"/>
  </g>

  <!-- TWO ICONIC ROUNDABOUTS (Круговые перекрёстки) -->
  <g>
    <circle cx="272" cy="444" r="68" fill="#DDE4EC" stroke="#7C8999" stroke-width="8"/>
    <circle cx="272" cy="444" r="50" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-dasharray="13 13"/>
    <circle cx="272" cy="444" r="32" fill="#6EC442" stroke="#4D8F2A" stroke-width="5.5"/>
    <circle cx="272" cy="444" r="12" fill="#FFD43B"/>

    <circle cx="888" cy="444" r="68" fill="#DDE4EC" stroke="#7C8999" stroke-width="8"/>
    <circle cx="888" cy="444" r="50" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-dasharray="13 13"/>
    <circle cx="888" cy="444" r="32" fill="#6EC442" stroke="#4D8F2A" stroke-width="5.5"/>
    <circle cx="888" cy="444" r="12" fill="#FF7878"/>
  </g>

  <!-- Crisp White Zebra Crosswalks -->
  <g fill="#FFFFFF" opacity="0.96">
    <!-- Front center crosswalk -->
    <rect x="572" y="608" width="12" height="54" rx="4"/>
    <rect x="592" y="608" width="12" height="54" rx="4"/>
    <rect x="612" y="608" width="12" height="54" rx="4"/>
    <!-- Left road crosswalk -->
    <rect x="68" y="392" width="52" height="10" rx="4"/>
    <rect x="68" y="408" width="52" height="10" rx="4"/>
    <rect x="68" y="424" width="52" height="10" rx="4"/>
    <!-- Right road crosswalk -->
    <rect x="1078" y="458" width="52" height="10" rx="4"/>
    <rect x="1078" y="474" width="52" height="10" rx="4"/>
    <rect x="1078" y="490" width="52" height="10" rx="4"/>
  </g>

  <!-- FRONT APRON LANDMARKS (100% unobstructed in front of the Capybara's paws!) -->
  <!-- 1. Parking Lot with crisp blue "P" badge & parked car -->
  <g transform="translate(332 496)">
    <rect x="0" y="0" width="184" height="86" rx="15" fill="#B6C0CC" stroke="#6F7C8C" stroke-width="6"/>
    <line x1="68" y1="8" x2="68" y2="54" stroke="#FFFFFF" stroke-width="4.5"/>
    <line x1="126" y1="8" x2="126" y2="54" stroke="#FFFFFF" stroke-width="4.5"/>
    <rect x="14" y="22" width="40" height="40" rx="10" fill="#1CB0F6" stroke="#FFFFFF" stroke-width="4"/>
    <text x="34" y="51" text-anchor="middle" font-family="Nunito, Inter, sans-serif" font-size="27" font-weight="900" fill="#FFFFFF">P</text>
  </g>
  {_toy_car(486, 534, "#FF7043", 90)}

  <!-- 2. Cozy Orange-Roof House in front-center block -->
  {_house(548, 504, "#FF9600", "#FFF8EC", 90, 62)}

  <!-- 3. Sparkling Blue Duck Pond in front-right block -->
  <g>
    <path d="M684 504 C716 482 792 484 824 510 C852 534 836 574 790 582 C736 592 674 574 666 544 C660 524 668 514 684 504 Z"
          fill="#4FC3F7" stroke="#2A7EA6" stroke-width="6"/>
    <path d="M704 526 C730 516 774 518 796 532" stroke="#B3E8FF" stroke-width="7" stroke-linecap="round" opacity="0.82"/>
    <circle cx="764" cy="552" r="9" fill="#FFD43B" stroke="#8C5214" stroke-width="3"/>
  </g>

  <!-- UPPER & SIDE BLOCK HOUSES (zero road overlap!) -->
  {_house(140, 214, "#E84B4B", "#FFF5E4", 82, 58)}
  {_house(334, 152, "#FF6B6B", "#FFF5E4", 86, 58)}
  {_house(742, 152, "#3898EC", "#F4FAFF", 86, 58)}
  {_house(962, 488, "#E84B4B", "#FFF5E4", 78, 54)}

  <!-- Rounded Duolingo Park Trees neatly inside grass blocks -->
  {_tree(182, 166, 20)}
  {_tree(180, 326, 22)}
  {_tree(182, 526, 24)}
  {_tree(360, 344, 22)}
  {_tree(782, 340, 22)}
  {_tree(1002, 434, 20)}

  <!-- Tiny Colorful Toy Cars driving cleanly inside asphalt lanes! -->
  {_toy_car(574, 418, "#FF5252", -2)}
  {_toy_car(742, 636, "#FFCA28", 178)}
  {_toy_car(398, 636, "#2ECC71", 4)}
  {_toy_car(98, 492, "#1CB0F6", 84)}
  {_toy_car(1106, 324, "#A55EEA", -86)}

  <!-- Clean stitched dark-emerald fabric binding around outer edge of playmat -->
  <rect x="14" y="14" width="1172" height="692" rx="56" fill="none" stroke="#2D6A3E" stroke-width="26"/>
  <rect x="18" y="18" width="1164" height="684" rx="52" fill="none" stroke="#B6F0C2" stroke-width="5" stroke-dasharray="18 16" opacity="0.65"/>
""")


def _find_persp_coeffs(dst_pts: list[tuple[float, float]], src_pts: list[tuple[float, float]]) -> list[float]:
    """Solve 8-DOF homography mapping destination pixel (x,y) -> source pixel (u,v)."""
    matrix = []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    A = np.array(matrix, dtype=np.float64)
    B = np.array([c for pt in src_pts for c in pt], dtype=np.float64)
    return np.linalg.solve(A, B).tolist()


def project_rug_to_perspective(
    flat_img: Image.Image,
    edge_color: tuple[int, int, int],
    outline_color: tuple[int, int, int],
    tassel_color: tuple[int, int, int] | None = None,
) -> Image.Image:
    """
    Projects a crisp flat 2D rug texture into a unified slightly-elevated frontal
    3D floor perspective with rounded edges, thick physical carpet front rim,
    optional woven side tassels, and grounded floor shadow.
    """
    W, H = OUT_W * SS, OUT_H * SS
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Rounded mask on the flat artwork so corners round smoothly even after perspective warp!
    fw, fh = flat_img.size
    rmask = Image.new("L", (fw, fh), 0)
    mdraw = ImageDraw.Draw(rmask)
    mdraw.rounded_rectangle([0, 0, fw - 1, fh - 1], radius=int(fw * 0.055), fill=255)
    flat_rgba = flat_img.convert("RGBA")
    r, g, b, a = flat_rgba.split()
    flat_rgba.putalpha(Image.composite(a, Image.new("L", (fw, fh), 0), rmask))

    # Unified elevated frontal perspective trapezoid (wider at front, narrower at back!)
    # Leaves clean breathing margin for soft floor shadow & side tassels.
    top_y = int(H * 0.14)
    bot_y = int(H * 0.80)
    top_inset = int(W * 0.145)
    bot_inset = int(W * 0.048)

    dst_quad = [
        (top_inset, top_y),
        (W - top_inset, top_y),
        (W - bot_inset, bot_y),
        (bot_inset, bot_y),
    ]
    src_quad = [(0, 0), (fw, 0), (fw, fh), (0, fh)]
    coeffs = _find_persp_coeffs(dst_quad, src_quad)

    warped_top = flat_rgba.transform((W, H), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
    top_alpha = warped_top.split()[3]

    # 1. Soft grounded floor drop shadow slightly beneath & behind front lip
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh_alpha = top_alpha.point(lambda p: int(p * 0.22))
    sh_fill = Image.new("RGBA", (W, H), (35, 58, 92, 255))
    sh_fill.putalpha(sh_alpha)
    shadow_layer.paste(sh_fill, (0, int(18 * SS)), sh_fill)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=9 * SS))
    canvas = Image.alpha_composite(canvas, shadow_layer)

    # 2. Optional cute side woven fringe tassels along the left & right slanted edges!
    if tassel_color is not None:
        tassel_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tdraw = ImageDraw.Draw(tassel_layer)
        num_tassels = 9
        for i in range(num_tassels):
            t = (i + 0.5) / num_tassels
            ly = top_y + (bot_y - top_y) * t
            lx = top_inset + (bot_inset - top_inset) * t
            rx = (W - top_inset) + ((W - bot_inset) - (W - top_inset)) * t
            tlen = (16 + 10 * t) * SS
            th = int((6.5 + 2.5 * t) * SS)
            # Left fringe strand
            tdraw.line([(lx + 4 * SS, ly + 4 * SS), (lx - tlen, ly + 7 * SS)], fill=(*outline_color, 255), width=th + 4 * SS)
            tdraw.line([(lx + 4 * SS, ly + 4 * SS), (lx - tlen, ly + 7 * SS)], fill=(*tassel_color, 255), width=th)
            # Right fringe strand
            tdraw.line([(rx - 4 * SS, ly + 4 * SS), (rx + tlen, ly + 7 * SS)], fill=(*outline_color, 255), width=th + 4 * SS)
            tdraw.line([(rx - 4 * SS, ly + 4 * SS), (rx + tlen, ly + 7 * SS)], fill=(*tassel_color, 255), width=th)
        canvas = Image.alpha_composite(canvas, tassel_layer)

    # 3. Physical 3D carpet edge thickness (extruded downward by 11px in final space!)
    thick_px = int(11 * SS)
    outline_px = int(3.5 * SS)
    # Outer dark outline silhouette
    rim_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out_fill = Image.new("RGBA", (W, H), (*outline_color, 255))
    out_fill.putalpha(top_alpha)
    for dy in range(thick_px + outline_px, -outline_px - 1, -2):
        rim_layer.alpha_composite(out_fill, (0, dy))
    for dx in (-outline_px, outline_px):
        rim_layer.alpha_composite(out_fill, (dx, 0))
        rim_layer.alpha_composite(out_fill, (dx, thick_px))

    # Colored front thickness wall (just inside the outline)
    edge_fill = Image.new("RGBA", (W, H), (*edge_color, 255))
    edge_fill.putalpha(top_alpha)
    for dy in range(thick_px, 0, -2):
        rim_layer.alpha_composite(edge_fill, (0, dy))

    canvas = Image.alpha_composite(canvas, rim_layer)

    # 4. Crisp top rug surface
    canvas = Image.alpha_composite(canvas, warped_top)

    # Downsample smoothly 2x -> 1x (720x340) for razor-sharp anti-aliased edges!
    return canvas.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)


RUG_SPECS = [
    ("rug_sunny_yellow", FLAT_SUNNY_YELLOW, (217, 146, 14), (140, 84, 8), (255, 241, 184)),
    ("rug_tangerine_orange", FLAT_TANGERINE_ORANGE, (194, 88, 16), (122, 50, 8), (255, 232, 201)),
    ("rug_sky_cloud", FLAT_SKY_CLOUD, (56, 98, 158), (34, 62, 105), (230, 242, 255)),
    ("rug_pastel_rainbow", FLAT_PASTEL_RAINBOW, (132, 82, 184), (72, 46, 102), (255, 244, 224)),
    ("rug_starry_meadow", FLAT_STARRY_MEADOW, (72, 145, 34), (44, 92, 20), (255, 246, 209)),
    ("rug_city_roads", FLAT_CITY_ROADS, (38, 94, 56), (25, 64, 38), None),
]


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": FLAT_W, "height": FLAT_H}, device_scale_factor=1)
        page = await context.new_page()

        for rug_id, svg_str, edge_rgb, out_rgb, tassel_rgb in RUG_SPECS:
            html = f"""<!DOCTYPE html>
            <html><head><style>
              * {{ margin: 0; padding: 0; }}
              html, body {{ width: {FLAT_W}px; height: {FLAT_H}px; background: transparent; overflow: hidden; }}
              svg {{ display: block; width: {FLAT_W}px; height: {FLAT_H}px; }}
            </style></head><body>{svg_str}</body></html>"""
            await page.set_content(html, wait_until="load")
            png_bytes = await page.screenshot(omit_background=True)
            flat_im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
            persp_im = project_rug_to_perspective(flat_im, edge_rgb, out_rgb, tassel_rgb)
            out_path = RUGS_DIR / f"{rug_id}.png"
            persp_im.save(out_path, optimize=True)
            print(f"Generated {out_path.name} ({persp_im.size}, {out_path.stat().st_size} bytes)")

        await browser.close()
    print("ALL_6_PERSPECTIVE_RUGS_GENERATED")


if __name__ == "__main__":
    asyncio.run(main())

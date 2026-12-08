"""
Generates Scrollify's custom Shop storefront icon (assets/pet/ui/shop_icon.png)
in Scrollify's warm storybook vector style, faithfully matching the user's attached
classic storefront color reference (warm yellow/orange facade, red & white striped
scalloped awning, cool slate-gray frames, sky-blue glass window & door, top signboard).
"""
from __future__ import annotations

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(r"d:\Загрузки\scrollify google")
OUT_PATH = ROOT / "assets" / "pet" / "ui" / "shop_icon.png"

SHOP_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512" fill="none">
  <defs>
    <linearGradient id="wallGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFE082"/>
      <stop offset="100%" stop-color="#FFD062"/>
    </linearGradient>
    <linearGradient id="trimGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFA94D"/>
      <stop offset="100%" stop-color="#F29132"/>
    </linearGradient>
    <linearGradient id="glassGrad" x1="15%" y1="10%" x2="85%" y2="95%">
      <stop offset="0%" stop-color="#C9EDFF"/>
      <stop offset="100%" stop-color="#9BD7FA"/>
    </linearGradient>
    <linearGradient id="signGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFE07D"/>
      <stop offset="65%" stop-color="#FFC952"/>
      <stop offset="100%" stop-color="#F7A73B"/>
    </linearGradient>
    <clipPath id="winClip">
      <rect x="78" y="274" width="212" height="148" rx="10"/>
    </clipPath>
    <clipPath id="doorClip">
      <rect x="352" y="274" width="76" height="114" rx="8"/>
    </clipPath>
  </defs>

  <!-- Subtle grounded floor shadow -->
  <ellipse cx="256" cy="482" rx="224" ry="18" fill="#5A667A" opacity="0.16"/>

  <!-- Upper roof parapet (warm golden yellow behind signboard) -->
  <rect x="44" y="64" width="424" height="72" rx="18" fill="#FFD972"/>

  <!-- Top Signboard (cool slate-blue-gray frame + warm golden-orange board) -->
  <rect x="112" y="24" width="288" height="92" rx="24" fill="#9AA7BE"/>
  <rect x="130" y="42" width="252" height="56" rx="12" fill="url(#signGrad)"/>
  <rect x="130" y="76" width="252" height="22" rx="0" fill="#F7A53B" opacity="0.82"/>
  <rect x="130" y="42" width="252" height="56" rx="12" fill="none" stroke="#8C99B0" stroke-width="2" opacity="0.35"/>

  <!-- Main Storefront Wall (warm sunny yellow!) -->
  <rect x="42" y="198" width="428" height="268" rx="10" fill="url(#wallGrad)"/>

  <!-- Warm orange lower wainscoting stripe -->
  <rect x="42" y="388" width="428" height="78" fill="url(#trimGrad)"/>

  <!-- Soft wavy shadow cast by awning scallops onto yellow wall -->
  <path d="M42 208
           C42 230 96 230 96 208
           C96 230 149 230 149 208
           C149 230 202 230 202 208
           C202 230 256 230 256 208
           C256 230 309 230 309 208
           C309 230 362 230 362 208
           C362 230 416 230 416 208
           C416 230 470 230 470 208
           L470 228
           C470 246 416 246 416 228
           C416 246 362 246 362 228
           C362 246 309 246 309 228
           C309 246 256 246 256 228
           C256 246 202 246 202 228
           C202 246 149 246 149 228
           C149 246 96 246 96 228
           C96 246 42 246 42 228 Z"
        fill="#F5A640" opacity="0.65"/>

  <!-- Left Large Display Window (cool slate-gray frame + sky-blue glass with diagonal shine) -->
  <rect x="62" y="258" width="244" height="180" rx="18" fill="#8D9AB0"/>
  <rect x="78" y="274" width="212" height="148" rx="10" fill="url(#glassGrad)"/>
  <g clip-path="url(#winClip)">
    <path d="M90 264 L164 264 L286 432 L212 432 Z" fill="#FFFFFF" opacity="0.34"/>
    <path d="M184 264 L212 264 L322 418 L294 418 Z" fill="#FFFFFF" opacity="0.26"/>
    <!-- Subtle inner window top reflection -->
    <rect x="78" y="274" width="212" height="14" fill="#7FBFE8" opacity="0.32"/>
  </g>

  <!-- Right Entrance Door (cool slate-gray frame + upper sky-blue window + lower solid panel) -->
  <rect x="334" y="258" width="112" height="208" rx="16" fill="#8D9AB0"/>
  <rect x="352" y="274" width="76" height="114" rx="8" fill="url(#glassGrad)"/>
  <g clip-path="url(#doorClip)">
    <path d="M356 266 L392 266 L444 396 L408 396 Z" fill="#FFFFFF" opacity="0.34"/>
    <rect x="352" y="274" width="76" height="12" fill="#7FBFE8" opacity="0.30"/>
  </g>
  <!-- Small door handle dot -->
  <circle cx="354" cy="414" r="6" fill="#C4CEDE"/>

  <!-- Ground Stone Sill / Curb -->
  <rect x="24" y="458" width="464" height="22" rx="11" fill="#8A96AB"/>
  <rect x="24" y="458" width="464" height="9" rx="4.5" fill="#A6B1C4" opacity="0.55"/>

  <!-- Classic Coral-Red & Crisp Off-White Slanted Awning (9 alternating stripes!) -->
  <!-- Slanted roof trapezoid stripes (y=108..184) -->
  <polygon points="44,108 91,108 79,184 24,184" fill="#FF5D5D"/>
  <polygon points="91,108 138,108 131,184 79,184" fill="#F2F6FC"/>
  <polygon points="138,108 185,108 182,184 131,184" fill="#FF5D5D"/>
  <polygon points="185,108 232,108 233,184 182,184" fill="#F2F6FC"/>
  <polygon points="232,108 280,108 285,184 233,184" fill="#FF5D5D"/>
  <polygon points="280,108 327,108 336,184 285,184" fill="#F2F6FC"/>
  <polygon points="327,108 374,108 387,184 336,184" fill="#FF5D5D"/>
  <polygon points="374,108 421,108 438,184 387,184" fill="#F2F6FC"/>
  <polygon points="421,108 468,108 488,184 438,184" fill="#FF5D5D"/>

  <!-- Subtle top highlight across awning slope -->
  <polygon points="44,108 468,108 474,126 38,126" fill="#FFFFFF" opacity="0.16"/>

  <!-- Scalloped hanging valance flaps (darker coral-red & soft cool-white shading!) -->
  <path d="M24 184 H79 V196 A27.5 27.5 0 0 1 24 196 Z" fill="#D94545"/>
  <path d="M79 184 H131 V196 A26 26 0 0 1 79 196 Z" fill="#CBD5E4"/>
  <path d="M131 184 H182 V196 A25.5 25.5 0 0 1 131 196 Z" fill="#D94545"/>
  <path d="M182 184 H233 V196 A25.5 25.5 0 0 1 182 196 Z" fill="#CBD5E4"/>
  <path d="M233 184 H285 V196 A26 26 0 0 1 233 196 Z" fill="#D94545"/>
  <path d="M285 184 H336 V196 A25.5 25.5 0 0 1 285 196 Z" fill="#CBD5E4"/>
  <path d="M336 184 H387 V196 A25.5 25.5 0 0 1 336 196 Z" fill="#D94545"/>
  <path d="M387 184 H438 V196 A25.5 25.5 0 0 1 387 196 Z" fill="#CBD5E4"/>
  <path d="M438 184 H488 V196 A25 25 0 0 1 438 196 Z" fill="#D94545"/>
</svg>"""


async def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 512, "height": 512}, device_scale_factor=1)
        page = await context.new_page()
        html = f"""<!DOCTYPE html>
        <html><head><style>
          * {{ margin: 0; padding: 0; }}
          html, body {{ width: 512px; height: 512px; background: transparent; overflow: hidden; }}
          svg {{ display: block; width: 512px; height: 512px; }}
        </style></head><body>{SHOP_SVG}</body></html>"""
        await page.set_content(html, wait_until="load")
        await page.screenshot(path=str(OUT_PATH), omit_background=True)
        await browser.close()
    print(f"Generated {OUT_PATH.name} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    asyncio.run(main())

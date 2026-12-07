"""
High-craft vector-illustrated generator for all 11 Scrollify Capybara Pet items.
Renders crisp, antialiased, zero-halo 512x512 transparent PNG sprites via headless Chromium SVG,
designed specifically to match the Scrollify Capybara's warm storybook illustration style
(3/4 left-facing perspective, warm tone-on-tone outlines, cel-shading, creamy specular pills).
"""
from __future__ import annotations

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(r"d:\Загрузки\scrollify google")
ITEMS_DIR = ROOT / "assets" / "pet" / "items"
ITEMS_DIR.mkdir(parents=True, exist_ok=True)


def wrap_svg(inner: str, viewbox: str = "0 0 512 512") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="{viewbox}" fill="none">
{inner}
</svg>"""


# ---------------------------------------------------------------------------
# 1. HEAD: Yuzu / Mandarin Crown (acc_yuzu_hat)
# Warm citrus mandarin with peel texture, glossy highlights, twin veined leaves,
# and subtle underside contact shadow for snug seating between capybara's ears.
# ---------------------------------------------------------------------------
SVG_YUZU_HAT = wrap_svg("""
  <defs>
    <radialGradient id="yuzuBody" cx="38%" cy="32%" r="68%">
      <stop offset="0%" stop-color="#FFC247"/>
      <stop offset="52%" stop-color="#FF9624"/>
      <stop offset="100%" stop-color="#E46914"/>
    </radialGradient>
    <linearGradient id="leafL" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#9BD355"/>
      <stop offset="100%" stop-color="#5B9B30"/>
    </linearGradient>
    <linearGradient id="leafR" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#59982F"/>
      <stop offset="100%" stop-color="#8CCB4C"/>
    </linearGradient>
  </defs>

  <!-- Soft contact shadow where mandarin rests on head -->
  <ellipse cx="256" cy="436" rx="116" ry="20" fill="#7D3E16" opacity="0.24"/>

  <!-- Left leaf -->
  <path d="M248 164 C218 112 152 94 114 114 C122 162 174 196 244 180 Z"
        fill="url(#leafL)" stroke="#3D6B20" stroke-width="10" stroke-linejoin="round"/>
  <path d="M138 124 C172 138 206 154 236 170" stroke="#3D6B20" stroke-width="5.5" stroke-linecap="round" opacity="0.65"/>

  <!-- Right leaf (larger, lively tilt) -->
  <path d="M262 162 C282 96 352 62 406 82 C398 144 344 192 266 178 Z"
        fill="url(#leafR)" stroke="#3D6B20" stroke-width="10" stroke-linejoin="round"/>
  <path d="M276 168 C312 142 350 116 382 96" stroke="#3D6B20" stroke-width="5.5" stroke-linecap="round" opacity="0.65"/>
  <path d="M312 110 C334 98 354 91 372 88" stroke="#D3F29B" stroke-width="5" stroke-linecap="round" opacity="0.7"/>

  <!-- Main plump mandarin body -->
  <path d="M256 168 C356 168 424 226 424 308 C424 392 354 442 256 442 C158 442 88 392 88 308 C88 226 156 168 256 168 Z"
        fill="url(#yuzuBody)" stroke="#8F3F12" stroke-width="11"/>

  <!-- Deep cel-shaded crescent along bottom-right -->
  <path d="M388 232 C412 264 418 310 404 352 C384 404 328 434 256 434 C204 434 162 418 134 392 C172 408 214 414 256 410 C334 402 384 348 392 276 C394 260 392 246 388 232 Z"
        fill="#C9550E" opacity="0.42"/>

  <!-- Subtle warm rim highlight on left curve -->
  <path d="M136 254 C146 232 164 214 188 202" stroke="#FFE6A3" stroke-width="16" stroke-linecap="round" opacity="0.82"/>
  <circle cx="126" cy="284" r="9" fill="#FFE6A3" opacity="0.82"/>

  <!-- Citrus peel dimples -->
  <g fill="#B84B0E" opacity="0.45">
    <circle cx="332" cy="252" r="5.5"/>
    <circle cx="358" cy="282" r="6"/>
    <circle cx="342" cy="316" r="5"/>
    <circle cx="316" cy="354" r="5.5"/>
    <circle cx="282" cy="378" r="5"/>
    <circle cx="212" cy="370" r="4.5"/>
    <circle cx="176" cy="342" r="5"/>
  </g>

  <!-- Calyx star & curved woody stem -->
  <path d="M256 174 L270 166 L264 182 L284 188 L266 196 L274 210 L256 199 L238 210 L246 196 L228 188 L248 182 L242 166 Z"
        fill="#4E8328" stroke="#37611A" stroke-width="4" stroke-linejoin="round"/>
  <path d="M256 184 C256 154 250 132 242 114" stroke="#4D6E25" stroke-width="15" stroke-linecap="round"/>
  <path d="M256 184 C256 154 250 132 242 114" stroke="#759E3A" stroke-width="6" stroke-linecap="round"/>
""")


# ---------------------------------------------------------------------------
# 2. HEAD: Sky Bucket Hat (acc_bucket_hat) — 3/4 LEFT PERSPECTIVE!
# Detailed canvas bucket hat with curved brim hugging the capybara's brow,
# triple topstitching, woven hatband + Scrollify orange tag, inner brim cavity.
# ---------------------------------------------------------------------------
SVG_BUCKET_HAT = wrap_svg("""
  <defs>
    <linearGradient id="hatCrown" x1="18%" y1="12%" x2="88%" y2="85%">
      <stop offset="0%" stop-color="#87B4EA"/>
      <stop offset="52%" stop-color="#5C89C6"/>
      <stop offset="100%" stop-color="#436DA5"/>
    </linearGradient>
    <linearGradient id="hatTop" x1="15%" y1="15%" x2="85%" y2="85%">
      <stop offset="0%" stop-color="#A6CBF5"/>
      <stop offset="100%" stop-color="#6A97D3"/>
    </linearGradient>
    <linearGradient id="hatBrim" x1="10%" y1="20%" x2="90%" y2="85%">
      <stop offset="0%" stop-color="#76A4DF"/>
      <stop offset="58%" stop-color="#537FBC"/>
      <stop offset="100%" stop-color="#3C6399"/>
    </linearGradient>
    <linearGradient id="hatBand" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#456EA7"/>
      <stop offset="55%" stop-color="#385B8E"/>
      <stop offset="100%" stop-color="#2D4A75"/>
    </linearGradient>
  </defs>

  <g transform="rotate(-7 256 260)">
    <!-- Soft underside shadow onto capybara's head -->
    <ellipse cx="256" cy="364" rx="188" ry="30" fill="#6E3917" opacity="0.18"/>

    <!-- Inner dark underside cavity of the brim (gives real 3D depth on head!) -->
    <path d="M56 324 C104 378 408 378 456 324 C422 292 90 292 56 324 Z"
          fill="#2E4B78" stroke="#243B5E" stroke-width="10" stroke-linejoin="round"/>

    <!-- Sloped canvas brim wrapping gently down over forehead & sides -->
    <path d="M126 246 C86 270 50 296 42 322 C96 364 182 372 258 370 C338 368 418 356 470 318 C456 290 424 266 386 246 Z"
          fill="url(#hatBrim)" stroke="#29436B" stroke-width="11" stroke-linejoin="round"/>

    <!-- Brim cel-shadow on right side -->
    <path d="M342 252 C382 272 418 298 446 326 C460 321 466 318 466 316 C452 290 422 268 386 248 Z"
          fill="#2D4B78" opacity="0.34"/>

    <!-- Triple stitched canvas rings on brim -->
    <path d="M72 318 C134 352 380 352 442 314" stroke="#B7D5F7" stroke-width="3.5" stroke-dasharray="9 8" stroke-linecap="round" opacity="0.65"/>
    <path d="M90 298 C148 330 366 330 424 294" stroke="#29436B" stroke-width="3" stroke-dasharray="8 8" stroke-linecap="round" opacity="0.40"/>
    <path d="M108 278 C162 308 350 308 404 274" stroke="#B7D5F7" stroke-width="3" stroke-dasharray="8 8" stroke-linecap="round" opacity="0.52"/>

    <!-- Main bucket crown -->
    <path d="M150 132 C140 164 132 212 126 250 C178 276 334 276 386 250 C380 212 372 164 362 132 C324 106 188 106 150 132 Z"
          fill="url(#hatCrown)" stroke="#29436B" stroke-width="11" stroke-linejoin="round"/>

    <!-- Right-side crown shading -->
    <path d="M322 128 C342 162 348 208 352 258 C366 254 378 250 382 248 C376 210 368 164 358 134 C348 128 336 126 322 128 Z"
          fill="#2C4A75" opacity="0.35"/>

    <!-- Flat-rounded bucket hat top oval -->
    <ellipse cx="256" cy="134" rx="108" ry="28" fill="url(#hatTop)" stroke="#29436B" stroke-width="10"/>
    <!-- Creamy specular highlight stroke on crown (matching capybara art style!) -->
    <path d="M180 124 C202 115 234 112 264 114" stroke="#DCEBFF" stroke-width="8" stroke-linecap="round" opacity="0.82"/>
    <path d="M160 168 C156 186 152 204 150 220" stroke="#C5DFFA" stroke-width="9" stroke-linecap="round" opacity="0.65"/>

    <!-- Stitched hatband ribbon -->
    <path d="M128 228 C184 254 328 254 384 228 L387 253 C330 280 182 280 125 253 Z"
          fill="url(#hatBand)" stroke="#243B5E" stroke-width="8" stroke-linejoin="round"/>

    <!-- Signature tiny Scrollify tangerine woven patch on left-front hatband -->
    <rect x="172" y="236" width="38" height="24" rx="7" fill="#F58B2E" stroke="#7A380C" stroke-width="5" transform="rotate(6 191 248)"/>
    <circle cx="191" cy="248" r="5" fill="#FFE6A8"/>

    <!-- Subtle stitched seam on crown -->
    <path d="M236 160 C234 188 232 212 232 238" stroke="#29436B" stroke-width="4" stroke-dasharray="7 7" stroke-linecap="round" opacity="0.35"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 3. HEAD: Scholar Graduation Cap (acc_grad_cap) — 3/4 LEFT PERSPECTIVE!
# Crisp beveled navy mortarboard + curved skullcap + golden braided cord & tassel.
# ---------------------------------------------------------------------------
SVG_GRAD_CAP = wrap_svg("""
  <defs>
    <linearGradient id="boardTop" x1="15%" y1="10%" x2="85%" y2="90%">
      <stop offset="0%" stop-color="#4A5F8C"/>
      <stop offset="55%" stop-color="#35466B"/>
      <stop offset="100%" stop-color="#273554"/>
    </linearGradient>
    <linearGradient id="skullBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#3A4C73"/>
      <stop offset="100%" stop-color="#212D47"/>
    </linearGradient>
    <linearGradient id="goldTassel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFD45C"/>
      <stop offset="60%" stop-color="#F5A623"/>
      <stop offset="100%" stop-color="#C97810"/>
    </linearGradient>
  </defs>

  <g transform="rotate(-6 256 256)">
    <!-- Subtle shadow on fur -->
    <ellipse cx="262" cy="368" rx="134" ry="22" fill="#6E3917" opacity="0.18"/>

    <!-- Snug curved skullcap hugging crown -->
    <path d="M138 230 C134 278 134 316 142 338 C184 374 338 374 382 336 C388 312 386 276 380 230 Z"
          fill="url(#skullBase)" stroke="#1B253B" stroke-width="11" stroke-linejoin="round"/>
    <!-- Highlight on left curve of skullcap -->
    <path d="M164 268 C164 290 166 310 172 326" stroke="#6B83B5" stroke-width="8" stroke-linecap="round" opacity="0.55"/>

    <!-- Mortarboard underside thickness bevel -->
    <path d="M48 214 L256 122 L464 206 L464 224 L256 306 L48 232 Z"
          fill="#1F2B45" stroke="#182136" stroke-width="10" stroke-linejoin="round"/>

    <!-- Mortarboard top diamond plane -->
    <path d="M48 210 L256 116 L464 202 L256 286 Z"
          fill="url(#boardTop)" stroke="#182136" stroke-width="11" stroke-linejoin="round"/>

    <!-- Soft top-edge highlight -->
    <path d="M96 204 L254 134 L344 172" stroke="#7A94C7" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.62"/>

    <!-- Golden braided cord draping cleanly down the left front side -->
    <path d="M256 196 C214 204 148 220 112 246 C96 258 94 284 96 318"
          stroke="#8C510B" stroke-width="18" stroke-linecap="round" fill="none"/>
    <path d="M256 196 C214 204 148 220 112 246 C96 258 94 284 96 318"
          stroke="url(#goldTassel)" stroke-width="10" stroke-linecap="round" fill="none"/>

    <!-- Center fabric button -->
    <ellipse cx="256" cy="196" rx="22" ry="12" fill="#2A3959" stroke="#182136" stroke-width="7"/>
    <ellipse cx="252" cy="193" rx="9" ry="4" fill="#6D84B5" opacity="0.7"/>

    <!-- Golden knot + layered tassel strands -->
    <circle cx="96" cy="322" r="17" fill="url(#goldTassel)" stroke="#8C510B" stroke-width="7"/>
    <path d="M84 334 L70 398 C84 408 108 408 122 398 L108 334 Z"
          fill="url(#goldTassel)" stroke="#8C510B" stroke-width="8" stroke-linejoin="round"/>
    <path d="M90 342 L84 396 M98 342 L98 398 M106 342 L111 395" stroke="#9C5B0E" stroke-width="3.5" stroke-linecap="round" opacity="0.6"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 4. EYES: Chill Sunglasses (acc_sun_glasses) — TRUE 3/4 LEFT PERSPECTIVE!
# Right (near) rounded-wayfarer lens over visible eye + curved saddle bridge
# + perspective-foreshortened far left lens + sleek temple arm to right ear!
# ---------------------------------------------------------------------------
SVG_SUN_GLASSES = wrap_svg("""
  <defs>
    <linearGradient id="sgFrame" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#76A4DF"/>
      <stop offset="52%" stop-color="#557DB5"/>
      <stop offset="100%" stop-color="#375787"/>
    </linearGradient>
    <linearGradient id="sgLens" x1="15%" y1="10%" x2="85%" y2="95%">
      <stop offset="0%" stop-color="#35486E"/>
      <stop offset="55%" stop-color="#222E47"/>
      <stop offset="100%" stop-color="#172033"/>
    </linearGradient>
  </defs>

  <g transform="rotate(-4 256 256)">
    <!-- Temple arm sweeping neatly back-upward toward the capybara's right ear -->
    <path d="M366 238 L466 196 C480 190 488 196 488 208 C488 218 480 226 468 232 L366 266 Z"
          fill="url(#sgFrame)" stroke="#243B5E" stroke-width="10" stroke-linejoin="round"/>
    <path d="M380 242 L464 206" stroke="#A6CBF5" stroke-width="4.5" stroke-linecap="round" opacity="0.72"/>

    <!-- Curved saddle bridge connecting far lens to near lens -->
    <path d="M150 240 C172 216 204 216 226 240 L220 264 C202 246 174 246 156 264 Z"
          fill="url(#sgFrame)" stroke="#243B5E" stroke-width="10" stroke-linejoin="round"/>

    <!-- Left (far, perspective-foreshortened) rounded lens & frame -->
    <ellipse cx="106" cy="256" rx="64" ry="86" fill="url(#sgFrame)" stroke="#243B5E" stroke-width="11"/>
    <ellipse cx="104" cy="258" rx="46" ry="67" fill="url(#sgLens)" stroke="#1B2840" stroke-width="5"/>
    <!-- Crisp diagonal glossy glare on far lens -->
    <path d="M74 234 L112 198 L128 212 L88 250 Z" fill="#9BC6F7" opacity="0.34"/>
    <path d="M84 268 L130 224 L138 232 L92 276 Z" fill="#FFFFFF" opacity="0.22"/>

    <!-- Right (near, prominent) rounded lens & sculpted frame -->
    <ellipse cx="294" cy="258" rx="90" ry="88" fill="url(#sgFrame)" stroke="#243B5E" stroke-width="11"/>
    <ellipse cx="294" cy="260" rx="70" ry="69" fill="url(#sgLens)" stroke="#1B2840" stroke-width="5"/>
    <!-- Glossy diagonal reflection streaks on near lens -->
    <path d="M242 244 L298 194 L322 212 L262 266 Z" fill="#A5CEFA" opacity="0.36"/>
    <path d="M262 288 L334 222 L344 234 L272 300 Z" fill="#FFFFFF" opacity="0.24"/>
    <!-- Rim bevel highlight -->
    <path d="M236 196 C264 176 312 174 344 192" stroke="#B7D7FA" stroke-width="6.5" stroke-linecap="round" opacity="0.78"/>
    <path d="M78 188 C94 176 116 176 132 186" stroke="#B7D7FA" stroke-width="5.5" stroke-linecap="round" opacity="0.72"/>

    <!-- Small silver hinge accent -->
    <rect x="364" y="242" width="16" height="12" rx="5" fill="#E3EFFC" stroke="#243B5E" stroke-width="3.5"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 5. EYES: Reading Glasses (acc_round_glasses) — TRUE 3/4 LEFT PERSPECTIVE!
# Warm honey-gold round wire frames with TRANSLUCENT crystal lenses & glare
# so the capybara's cute eye & blinking animation shine right through!
# ---------------------------------------------------------------------------
SVG_ROUND_GLASSES = wrap_svg("""
  <defs>
    <linearGradient id="rgMetal" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F2C77A"/>
      <stop offset="50%" stop-color="#C98A3E"/>
      <stop offset="100%" stop-color="#8F591E"/>
    </linearGradient>
    <linearGradient id="rgGlass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E6F4FF" stop-opacity="0.34"/>
      <stop offset="60%" stop-color="#CBE6FF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.22"/>
    </linearGradient>
  </defs>

  <g transform="rotate(-4 256 256)">
    <!-- Slender gold temple arm sweeping cleanly back to right ear (behind frame hinge) -->
    <path d="M372 246 L466 206 C478 201 486 206 486 215"
          stroke="#6E4114" stroke-width="18" stroke-linecap="round" fill="none"/>
    <path d="M372 246 L466 206 C478 201 486 206 486 215"
          stroke="url(#rgMetal)" stroke-width="9" stroke-linecap="round" fill="none"/>

    <!-- Curved gold nose bridge -->
    <path d="M158 248 C176 224 202 224 218 248"
          stroke="#6E4114" stroke-width="19" stroke-linecap="round" fill="none"/>
    <path d="M158 248 C176 224 202 224 218 248"
          stroke="url(#rgMetal)" stroke-width="10" stroke-linecap="round" fill="none"/>

    <!-- Left (far, perspective-foreshortened) clear lens + round gold frame -->
    <ellipse cx="106" cy="256" rx="58" ry="82" fill="url(#rgGlass)"/>
    <path d="M78 228 L114 196 L124 206 L86 240 Z" fill="#FFFFFF" opacity="0.56"/>
    <ellipse cx="106" cy="256" rx="58" ry="82" stroke="#6E4114" stroke-width="22"/>
    <ellipse cx="106" cy="256" rx="58" ry="82" stroke="url(#rgMetal)" stroke-width="12"/>
    <path d="M76 196 C92 182 114 180 132 190" stroke="#FFF2CC" stroke-width="4" stroke-linecap="round" opacity="0.82"/>

    <!-- Right (near, crisp round) clear lens + gold frame -->
    <circle cx="294" cy="258" r="82" fill="url(#rgGlass)"/>
    <path d="M242 238 L294 192 L310 206 L256 254 Z" fill="#FFFFFF" opacity="0.60"/>
    <path d="M266 274 L322 224 L328 232 L272 282 Z" fill="#FFFFFF" opacity="0.38"/>
    <circle cx="294" cy="258" r="82" stroke="#6E4114" stroke-width="22"/>
    <circle cx="294" cy="258" r="82" stroke="url(#rgMetal)" stroke-width="12"/>
    <path d="M242 196 C268 178 312 178 342 196" stroke="#FFF2CC" stroke-width="4.5" stroke-linecap="round" opacity="0.85"/>

    <!-- Tiny hinge stud -->
    <circle cx="376" cy="248" r="9" fill="#F2C77A" stroke="#6E4114" stroke-width="4"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 6. NECK: Cozy Blue Scarf (acc_blue_scarf) — TRUE 3/4 LEFT NECK WRAP!
# Curved plush knitted collar hugging the capybara's chubby neck with rib lines,
# cream + warm tangerine stripes, and a natural front-draped tail with fringe!
# ---------------------------------------------------------------------------
SVG_BLUE_SCARF = wrap_svg("""
  <defs>
    <linearGradient id="scBlue" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#76A4DE"/>
      <stop offset="55%" stop-color="#557DB5"/>
      <stop offset="100%" stop-color="#3E6399"/>
    </linearGradient>
    <linearGradient id="scTail" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6997D4"/>
      <stop offset="100%" stop-color="#41679E"/>
    </linearGradient>
    <clipPath id="tailClip">
      <path d="M168 258 C162 316 144 378 134 422 C164 434 218 434 246 420 C252 374 256 312 254 258 Z"/>
    </clipPath>
    <clipPath id="collarClip">
      <path d="M68 152 C74 128 106 122 140 134 C202 154 294 152 368 122 C406 106 436 116 444 146 C454 188 438 232 402 252 C320 294 176 296 98 252 C66 234 58 192 68 152 Z"/>
    </clipPath>
  </defs>

  <!-- Subtle shadow cast onto capybara's chest -->
  <path d="M98 258 C178 308 320 306 402 260 C384 282 324 316 250 318 C176 320 118 286 98 258 Z"
        fill="#753E1E" opacity="0.22"/>

  <!-- Back tail peeking slightly behind front tail -->
  <path d="M230 264 L274 258 C286 308 294 356 298 394 C272 404 244 404 224 396 Z"
        fill="#3F6499" stroke="#243B5E" stroke-width="10" stroke-linejoin="round"/>
  <!-- Fringe on back tail -->
  <g stroke="#243B5E" stroke-width="7" stroke-linecap="round">
    <line x1="242" y1="398" x2="244" y2="424"/>
    <line x1="262" y1="400" x2="266" y2="428"/>
    <line x1="282" y1="398" x2="288" y2="424"/>
  </g>
  <g stroke="#5E8AC7" stroke-width="4" stroke-linecap="round">
    <line x1="242" y1="398" x2="244" y2="424"/>
    <line x1="262" y1="400" x2="266" y2="428"/>
    <line x1="282" y1="398" x2="288" y2="424"/>
  </g>

  <!-- Front draped scarf tail -->
  <path d="M168 258 C162 316 144 378 134 422 C164 434 218 434 246 420 C252 374 256 312 254 258 Z"
        fill="url(#scTail)" stroke="#243B5E" stroke-width="11" stroke-linejoin="round"/>
  <g clip-path="url(#tailClip)">
    <!-- Cream & warm tangerine woven stripes -->
    <path d="M126 338 L266 348" stroke="#FFE9CE" stroke-width="12"/>
    <path d="M122 362 L266 372" stroke="#F48A2D" stroke-width="22"/>
    <path d="M118 386 L266 396" stroke="#FFE9CE" stroke-width="12"/>
    <!-- Subtle knit vertical texture -->
    <path d="M174 268 L156 422 M204 268 L192 426 M232 268 L226 422" stroke="#2D4A75" stroke-width="3.5" opacity="0.25"/>
  </g>
  <!-- Re-stroke tail cleanly -->
  <path d="M168 258 C162 316 144 378 134 422 C164 434 218 434 246 420 C252 374 256 312 254 258 Z"
        fill="none" stroke="#243B5E" stroke-width="11" stroke-linejoin="round"/>

  <!-- Cute individual rounded fringe tassels on front tail -->
  <g stroke="#243B5E" stroke-width="12" stroke-linecap="round">
    <line x1="146" y1="426" x2="140" y2="458"/>
    <line x1="168" y1="430" x2="164" y2="464"/>
    <line x1="191" y1="432" x2="190" y2="466"/>
    <line x1="214" y1="430" x2="215" y2="464"/>
    <line x1="235" y1="424" x2="239" y2="456"/>
  </g>
  <g stroke="#6C9AD6" stroke-width="6" stroke-linecap="round">
    <line x1="146" y1="426" x2="140" y2="458"/>
    <line x1="168" y1="430" x2="164" y2="464"/>
    <line x1="191" y1="432" x2="190" y2="466"/>
    <line x1="214" y1="430" x2="215" y2="464"/>
    <line x1="235" y1="424" x2="239" y2="456"/>
  </g>

  <!-- Main plush wrapped neck collar (3/4 U-curve hugging chin to nape!) -->
  <path d="M68 152 C74 128 106 122 140 134 C202 154 294 152 368 122 C406 106 436 116 444 146 C454 188 438 232 402 252 C320 294 176 296 98 252 C66 234 58 192 68 152 Z"
        fill="url(#scBlue)" stroke="#243B5E" stroke-width="11" stroke-linejoin="round"/>

  <g clip-path="url(#collarClip)">
    <!-- Cozy wrap fold shadow across middle -->
    <path d="M74 202 C164 244 328 242 436 190" stroke="#2D4A75" stroke-width="12" stroke-linecap="round" opacity="0.34"/>
    <!-- Left accent stripe band -->
    <path d="M126 126 C116 174 114 224 122 272" stroke="#F48A2D" stroke-width="18"/>
    <path d="M144 128 C134 176 132 226 140 276" stroke="#FFE9CE" stroke-width="10"/>
    <!-- Right accent stripe band -->
    <path d="M362 118 C374 166 378 214 370 268" stroke="#F48A2D" stroke-width="18"/>
    <path d="M344 124 C356 172 360 220 352 272" stroke="#FFE9CE" stroke-width="10"/>
    <!-- Soft knit highlight on front bulge -->
    <path d="M174 174 C216 184 268 184 312 174" stroke="#B6D6FA" stroke-width="9" stroke-linecap="round" opacity="0.65"/>
  </g>
  <!-- Crisp outer collar border -->
  <path d="M68 152 C74 128 106 122 140 134 C202 154 294 152 368 122 C406 106 436 116 444 146 C454 188 438 232 402 252 C320 294 176 296 98 252 C66 234 58 192 68 152 Z"
        fill="none" stroke="#243B5E" stroke-width="11" stroke-linejoin="round"/>
""")


# ---------------------------------------------------------------------------
# 7. NECK: Smart Bowtie (acc_bowtie) — 3/4 LEFT PERSPECTIVE!
# Crisp pleated bow tie in warm tangerine & Scrollify blue plaid, angled gently
# to nest right under the capybara's chin.
# ---------------------------------------------------------------------------
SVG_BOWTIE = wrap_svg("""
  <defs>
    <linearGradient id="bowOrg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFA544"/>
      <stop offset="55%" stop-color="#F27E24"/>
      <stop offset="100%" stop-color="#D45F12"/>
    </linearGradient>
    <pattern id="bowPlaid" width="38" height="38" patternUnits="userSpaceOnUse" patternTransform="rotate(42)">
      <rect width="38" height="38" fill="none"/>
      <rect x="0" y="0" width="11" height="38" fill="#557DB5" opacity="0.72"/>
      <rect x="0" y="0" width="38" height="11" fill="#557DB5" opacity="0.72"/>
      <rect x="14" y="0" width="3" height="38" fill="#FFE6BD" opacity="0.55"/>
    </pattern>
    <clipPath id="bowLeftClip">
      <path d="M214 236 C166 196 108 164 78 176 C54 186 52 246 58 282 C64 316 82 332 108 326 C142 318 184 296 216 276 Z"/>
    </clipPath>
    <clipPath id="bowRightClip">
      <path d="M276 234 C332 186 402 150 434 164 C462 178 466 244 458 286 C450 326 428 346 396 338 C356 328 310 302 274 276 Z"/>
    </clipPath>
  </defs>

  <g transform="rotate(-6 256 256)">
    <!-- Soft shadow cast under bow tie -->
    <ellipse cx="256" cy="316" rx="158" ry="28" fill="#753E1E" opacity="0.22"/>

    <!-- Left wing (slightly foreshortened for 3/4 left head pose) -->
    <path d="M214 236 C166 196 108 164 78 176 C54 186 52 246 58 282 C64 316 82 332 108 326 C142 318 184 296 216 276 Z"
          fill="url(#bowOrg)" stroke="#7E370D" stroke-width="11" stroke-linejoin="round"/>
    <g clip-path="url(#bowLeftClip)">
      <rect x="40" y="150" width="190" height="200" fill="url(#bowPlaid)"/>
      <path d="M62 292 C108 312 162 298 214 270 L214 334 L54 334 Z" fill="#9E420E" opacity="0.32"/>
      <!-- Pleat fold shadows near knot -->
      <path d="M150 236 L212 250 M154 272 L212 264" stroke="#7E370D" stroke-width="8" stroke-linecap="round" opacity="0.55"/>
    </g>
    <path d="M214 236 C166 196 108 164 78 176 C54 186 52 246 58 282 C64 316 82 332 108 326 C142 318 184 296 216 276 Z"
          fill="none" stroke="#7E370D" stroke-width="11" stroke-linejoin="round"/>

    <!-- Right wing (fuller in 3/4 view) -->
    <path d="M276 234 C332 186 402 150 434 164 C462 178 466 244 458 286 C450 326 428 346 396 338 C356 328 310 302 274 276 Z"
          fill="url(#bowOrg)" stroke="#7E370D" stroke-width="11" stroke-linejoin="round"/>
    <g clip-path="url(#bowRightClip)">
      <rect x="266" y="140" width="210" height="215" fill="url(#bowPlaid)"/>
      <path d="M276 272 C338 308 408 324 456 292 L462 346 L272 346 Z" fill="#9E420E" opacity="0.32"/>
      <!-- Pleat fold shadows near knot -->
      <path d="M342 234 L278 250 M340 274 L278 264" stroke="#7E370D" stroke-width="8" stroke-linecap="round" opacity="0.55"/>
      <!-- Crisp top-right highlight -->
      <path d="M352 194 C382 180 408 176 426 184" stroke="#FFE6BD" stroke-width="7" stroke-linecap="round" opacity="0.72"/>
    </g>
    <path d="M276 234 C332 186 402 150 434 164 C462 178 466 244 458 286 C450 326 428 346 396 338 C356 328 310 302 274 276 Z"
          fill="none" stroke="#7E370D" stroke-width="11" stroke-linejoin="round"/>

    <!-- Sculpted central knot -->
    <rect x="206" y="210" width="78" height="92" rx="28" fill="url(#bowOrg)" stroke="#7E370D" stroke-width="11"/>
    <path d="M226 228 C238 224 252 224 264 228" stroke="#FFE3B3" stroke-width="7" stroke-linecap="round" opacity="0.78"/>
    <path d="M220 282 C236 288 256 288 272 280" stroke="#A6460E" stroke-width="7" stroke-linecap="round" opacity="0.45"/>
  </g>
""")


# ---------------------------------------------------------------------------
# 8. TOY: Detailed Blue Paper Boat (toy_paper_boat) — FLOOR-GROUNDED BASE y=462!
# Rich layered origami sailboat matching capybara's storybook style: crisp folds,
# inner cabin shadow, striped waterline band, cute orange pennant flag, flat floor keel!
# ---------------------------------------------------------------------------
SVG_PAPER_BOAT = wrap_svg("""
  <defs>
    <linearGradient id="sailLit" x1="15%" y1="10%" x2="85%" y2="90%">
      <stop offset="0%" stop-color="#B9D9FC"/>
      <stop offset="55%" stop-color="#87B5EC"/>
      <stop offset="100%" stop-color="#6594D1"/>
    </linearGradient>
    <linearGradient id="sailShade" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6B9AD6"/>
      <stop offset="100%" stop-color="#4A74AE"/>
    </linearGradient>
    <linearGradient id="hullFront" x1="15%" y1="15%" x2="85%" y2="90%">
      <stop offset="0%" stop-color="#7BA9E3"/>
      <stop offset="58%" stop-color="#5580BC"/>
      <stop offset="100%" stop-color="#3E659C"/>
    </linearGradient>
    <linearGradient id="hullInner" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#35578A"/>
      <stop offset="100%" stop-color="#253F66"/>
    </linearGradient>
    <clipPath id="hullFrontClip">
      <path d="M36 296 L256 368 L476 296 L412 456 C378 466 134 466 100 456 Z"/>
    </clipPath>
  </defs>

  <!-- Cute orange pennant flag at mast peak -->
  <path d="M256 134 L256 86" stroke="#2B4770" stroke-width="10" stroke-linecap="round"/>
  <path d="M258 88 C286 84 312 94 334 102 C312 114 286 122 258 122 Z"
        fill="#F58C2F" stroke="#7D3B0D" stroke-width="8" stroke-linejoin="round"/>
  <path d="M268 100 L300 102" stroke="#FFE3B3" stroke-width="4.5" stroke-linecap="round" opacity="0.8"/>

  <!-- Inner hull shadow pocket (left & right wings) -->
  <path d="M40 296 L154 276 L358 276 L472 296 L256 378 Z"
        fill="url(#hullInner)" stroke="#264069" stroke-width="10" stroke-linejoin="round"/>

  <!-- Center origami pyramid sail (lit left face + shaded right face!) -->
  <path d="M256 128 L138 334 L256 370 Z"
        fill="url(#sailLit)" stroke="#264069" stroke-width="11" stroke-linejoin="round"/>
  <path d="M256 128 L374 334 L256 370 Z"
        fill="url(#sailShade)" stroke="#264069" stroke-width="11" stroke-linejoin="round"/>
  <!-- Crisp center ridge highlight -->
  <path d="M248 164 L168 308" stroke="#E4F1FF" stroke-width="8" stroke-linecap="round" opacity="0.72"/>

  <!-- Outer front folded hull (bow + stern + sturdy flat bottom sitting on floor y=462!) -->
  <path d="M36 296 L256 368 L476 296 L412 456 C378 466 134 466 100 456 Z"
        fill="url(#hullFront)" stroke="#264069" stroke-width="11" stroke-linejoin="round"/>

  <g clip-path="url(#hullFrontClip)">
    <!-- Lower origami diamond crease fold -->
    <path d="M100 458 L256 368 L412 458 Z" fill="#4670AA" opacity="0.65"/>
    <path d="M256 368 L476 296 L412 458 Z" fill="#325385" opacity="0.32"/>
    <!-- Decorative cream & orange waterline trim stripe -->
    <path d="M74 422 L438 422" stroke="#E8F2FF" stroke-width="12" opacity="0.88"/>
    <path d="M84 438 L428 438" stroke="#F48A2D" stroke-width="8" opacity="0.92"/>
    <!-- Upper rim folded edge highlight -->
    <path d="M58 310 L254 374" stroke="#B7D7FA" stroke-width="8" stroke-linecap="round" opacity="0.75"/>
    <!-- Tiny cute porthole detail -->
    <circle cx="152" cy="364" r="14" fill="#E8F3FF" stroke="#264069" stroke-width="6"/>
    <circle cx="360" cy="364" r="14" fill="#CBE0F8" stroke="#264069" stroke-width="6"/>
  </g>
  <!-- Crisp final hull stroke -->
  <path d="M36 296 L256 368 L476 296 L412 456 C378 466 134 466 100 456 Z"
        fill="none" stroke="#264069" stroke-width="11" stroke-linejoin="round"/>
  <path d="M100 456 L256 368 L412 456" fill="none" stroke="#264069" stroke-width="6" stroke-linejoin="round" opacity="0.45"/>
""")


# ---------------------------------------------------------------------------
# 9. TOY: Rubber Duck (toy_rubber_duck) — FLOOR-GROUNDED BASE y=462!
# Storybook kawaii duck matching capybara's warm outlines & creamy highlights.
# ---------------------------------------------------------------------------
SVG_RUBBER_DUCK = wrap_svg("""
  <defs>
    <radialGradient id="duckGold" cx="38%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#FFE770"/>
      <stop offset="56%" stop-color="#FFC933"/>
      <stop offset="100%" stop-color="#EBA115"/>
    </radialGradient>
    <linearGradient id="duckWing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFCA38"/>
      <stop offset="100%" stop-color="#E39210"/>
    </linearGradient>
    <linearGradient id="duckBeak" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF9742"/>
      <stop offset="100%" stop-color="#E06218"/>
    </linearGradient>
  </defs>

  <!-- Main rounded duck body & head with sturdy flat-curved base at y=462 -->
  <path d="M214 96 C276 96 318 136 318 192 C318 220 306 244 290 262 C328 272 372 266 408 238 C422 228 438 236 442 252 C452 292 452 344 434 386 C410 440 344 464 256 464 C168 464 102 436 86 382 C74 342 84 294 114 264 C118 260 122 256 126 252 C116 234 110 214 110 192 C110 136 152 96 214 96 Z"
        fill="url(#duckGold)" stroke="#8A5216" stroke-width="11" stroke-linejoin="round"/>

  <!-- Warm cel-shading along lower belly & tail -->
  <path d="M428 286 C434 334 422 384 396 414 C358 450 296 458 242 456 C182 454 134 436 106 404 C150 426 216 436 286 428 C362 418 410 374 422 310 Z"
        fill="#D6830D" opacity="0.38"/>

  <!-- Cute tuft curl on top of head -->
  <path d="M206 100 C210 74 234 68 242 84 C246 74 264 78 262 98"
        fill="#FFE05C" stroke="#8A5216" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Sculpted feathered wing -->
  <path d="M236 314 C272 296 334 296 368 318 C374 330 366 344 352 348 C364 358 358 374 342 380 C348 392 336 404 316 406 C272 412 222 396 214 360 C210 340 220 322 236 314 Z"
        fill="url(#duckWing)" stroke="#8A5216" stroke-width="9" stroke-linejoin="round"/>
  <path d="M250 328 C278 318 312 318 338 326" stroke="#FFE98A" stroke-width="7" stroke-linecap="round" opacity="0.72"/>

  <!-- Cute curved orange duck bill -->
  <path d="M124 200 C92 204 54 198 46 212 C38 228 62 252 104 256 C126 258 144 248 148 232 C152 216 142 198 124 200 Z"
        fill="url(#duckBeak)" stroke="#8A3E12" stroke-width="10" stroke-linejoin="round"/>
  <path d="M68 224 C88 230 112 232 132 228" stroke="#8A3E12" stroke-width="5" stroke-linecap="round" opacity="0.55"/>
  <path d="M74 210 C88 208 104 208 118 210" stroke="#FFD09B" stroke-width="5" stroke-linecap="round" opacity="0.75"/>

  <!-- Sparkling kawaii eye + rosy cheek matching capybara! -->
  <circle cx="182" cy="184" r="19" fill="#492821"/>
  <circle cx="176" cy="177" r="6.5" fill="#FFFFFF"/>
  <circle cx="188" cy="190" r="3" fill="#FFFFFF" opacity="0.8"/>
  <ellipse cx="212" cy="218" rx="22" ry="12" fill="#F58572" opacity="0.72"/>

  <!-- Creamy specular shine pill on forehead -->
  <path d="M168 126 C188 116 214 114 236 120" stroke="#FFF7C7" stroke-width="10" stroke-linecap="round" opacity="0.82"/>
""")


# ---------------------------------------------------------------------------
# 10. TOY: Orange Beach Ball (toy_orange_ball) — FLOOR-GROUNDED BASE y=462!
# Glossy 3D spherical beach ball with warm tangerine & cream panels + blue cap.
# ---------------------------------------------------------------------------
SVG_ORANGE_BALL = wrap_svg("""
  <defs>
    <radialGradient id="ballShade" cx="35%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="65%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#8A3A0A" stop-opacity="0.34"/>
    </radialGradient>
    <clipPath id="ballClip">
      <circle cx="256" cy="282" r="180"/>
    </clipPath>
  </defs>

  <g clip-path="url(#ballClip)">
    <!-- Base warm cream shell -->
    <circle cx="256" cy="282" r="180" fill="#FFF3E0"/>

    <!-- 3D curved tangerine panels radiating from top-right cap (318, 184) -->
    <path d="M318 184 C230 144 132 162 72 232 L72 100 L340 100 Z" fill="#F58025"/>
    <path d="M318 184 C232 232 152 324 128 456 L220 472 C242 356 286 254 318 184 Z" fill="#F58025"/>
    <path d="M318 184 C368 242 406 332 402 454 L452 380 C454 294 420 206 318 184 Z" fill="#F58025"/>

    <!-- Subtle panel seam lines -->
    <path d="M318 184 C230 144 132 162 72 232" stroke="#A64B12" stroke-width="5" opacity="0.35"/>
    <path d="M318 184 C232 232 152 324 128 456" stroke="#A64B12" stroke-width="5" opacity="0.35"/>
    <path d="M318 184 C286 254 242 356 220 472" stroke="#A64B12" stroke-width="5" opacity="0.35"/>
    <path d="M318 184 C368 242 406 332 402 454" stroke="#A64B12" stroke-width="5" opacity="0.35"/>

    <!-- Spherical 3D shading overlay -->
    <circle cx="256" cy="282" r="180" fill="url(#ballShade)"/>

    <!-- Scrollify-blue center vinyl cap -->
    <ellipse cx="318" cy="186" rx="44" ry="30" transform="rotate(28 318 186)"
             fill="#557DB5" stroke="#2B466E" stroke-width="8"/>
    <ellipse cx="312" cy="180" rx="16" ry="8" transform="rotate(28 312 180)" fill="#B8D7FA" opacity="0.72"/>

    <!-- Glossy vinyl shine arc on upper-left -->
    <path d="M126 218 C142 180 174 150 214 136" stroke="#FFFFFF" stroke-width="18" stroke-linecap="round" opacity="0.68"/>
    <circle cx="114" cy="252" r="10" fill="#FFFFFF" opacity="0.62"/>
  </g>

  <!-- Crisp warm outer rim -->
  <circle cx="256" cy="282" r="180" fill="none" stroke="#8C4214" stroke-width="11"/>
""")


# ---------------------------------------------------------------------------
# 11. TOY: Pocket Dictionary (toy_mini_book) — FLOOR-GROUNDED BASE y=462!
# Detailed Scrollify-blue hardcover dictionary with stitched spine bands,
# cream fanned pages, golden "A–Z" cover emblem, and orange satin bookmark!
# ---------------------------------------------------------------------------
SVG_MINI_BOOK = wrap_svg("""
  <defs>
    <linearGradient id="bkCover" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#76A4DF"/>
      <stop offset="55%" stop-color="#557DB5"/>
      <stop offset="100%" stop-color="#3E6399"/>
    </linearGradient>
    <linearGradient id="bkSpine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#3A5C8F"/>
      <stop offset="100%" stop-color="#4F77B0"/>
    </linearGradient>
    <linearGradient id="bkPages" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFF9EE"/>
      <stop offset="100%" stop-color="#F2DFC4"/>
    </linearGradient>
  </defs>

  <!-- Back hardcover board -->
  <rect x="114" y="102" width="298" height="354" rx="28" fill="#32507D" stroke="#223859" stroke-width="11"/>

  <!-- Cream fanned page block visible along right & bottom -->
  <path d="M132 114 L394 114 L394 422 C394 438 380 448 364 448 L132 448 Z"
        fill="url(#bkPages)" stroke="#8A6440" stroke-width="8" stroke-linejoin="round"/>
  <!-- Subtle page lines -->
  <line x1="378" y1="138" x2="378" y2="414" stroke="#D4B590" stroke-width="4" stroke-linecap="round"/>
  <line x1="146" y1="422" x2="366" y2="422" stroke="#D4B590" stroke-width="4.5" stroke-linecap="round"/>
  <line x1="146" y1="434" x2="364" y2="434" stroke="#D4B590" stroke-width="4.5" stroke-linecap="round"/>

  <!-- Front hardcover board -->
  <path d="M126 88 L352 88 C368 88 380 100 380 116 L380 386 C380 402 368 414 352 414 L126 414 C106 414 96 400 96 382 L96 118 C96 100 108 88 126 88 Z"
        fill="url(#bkCover)" stroke="#223859" stroke-width="11" stroke-linejoin="round"/>

  <!-- Sculpted book spine on left with raised decorative bands -->
  <path d="M126 88 L158 88 L158 414 L126 414 C106 414 96 400 96 382 L96 118 C96 100 108 88 126 88 Z"
        fill="url(#bkSpine)" stroke="#223859" stroke-width="10" stroke-linejoin="round"/>
  <path d="M100 156 L156 156 M100 346 L156 346" stroke="#223859" stroke-width="7"/>
  <path d="M114 114 L114 388" stroke="#99C2F2" stroke-width="5" stroke-linecap="round" opacity="0.45"/>

  <!-- Embossed cream & gold title plaque on cover -->
  <rect x="190" y="148" width="154" height="86" rx="18" fill="#FFF7EB" stroke="#2B466E" stroke-width="7"/>
  <text x="267" y="206" text-anchor="middle" font-family="Nunito, Inter, sans-serif" font-size="48" font-weight="800" fill="#3B5F96" letter-spacing="2">A–Z</text>

  <!-- Subtle stitched cover frame lines -->
  <path d="M196 270 L338 270" stroke="#B7D6FA" stroke-width="7" stroke-linecap="round" opacity="0.72"/>
  <path d="M218 296 L316 296" stroke="#B7D6FA" stroke-width="6" stroke-linecap="round" opacity="0.52"/>

  <!-- Curved spine bottom wrap into pages (gives real hardcover thickness resting on floor!) -->
  <path d="M96 382 C96 426 114 456 152 456 L364 456 C380 456 392 444 392 430"
        fill="none" stroke="#223859" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Tangerine satin bookmark ribbon draping cleanly out of the bottom pages -->
  <path d="M298 414 L298 470 L318 456 L338 470 L338 414 Z"
        fill="#F5862A" stroke="#7E390D" stroke-width="7" stroke-linejoin="round"/>
  <path d="M312 424 L312 452" stroke="#FFD699" stroke-width="4" stroke-linecap="round" opacity="0.75"/>
""")


ALL_ITEMS: dict[str, str] = {
    "acc_yuzu_hat": SVG_YUZU_HAT,
    "acc_bucket_hat": SVG_BUCKET_HAT,
    "acc_grad_cap": SVG_GRAD_CAP,
    "acc_sun_glasses": SVG_SUN_GLASSES,
    "acc_round_glasses": SVG_ROUND_GLASSES,
    "acc_blue_scarf": SVG_BLUE_SCARF,
    "acc_bowtie": SVG_BOWTIE,
    "toy_paper_boat": SVG_PAPER_BOAT,
    "toy_rubber_duck": SVG_RUBBER_DUCK,
    "toy_orange_ball": SVG_ORANGE_BALL,
    "toy_mini_book": SVG_MINI_BOOK,
}


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 512, "height": 512}, device_scale_factor=1)
        page = await context.new_page()

        for item_id, svg_markup in ALL_ITEMS.items():
            html = f"""<!DOCTYPE html>
            <html><head><style>
              * {{ margin: 0; padding: 0; }}
              html, body {{ width: 512px; height: 512px; background: transparent; overflow: hidden; }}
              svg {{ display: block; width: 512px; height: 512px; }}
            </style></head><body>{svg_markup}</body></html>"""
            await page.set_content(html, wait_until="load")
            out_path = ITEMS_DIR / f"{item_id}.png"
            await page.screenshot(path=str(out_path), omit_background=True)
            print(f"Generated {out_path.name} ({out_path.stat().st_size} bytes)")

        await browser.close()
    print("ALL_11_PET_SPRITES_GENERATED")


if __name__ == "__main__":
    asyncio.run(main())

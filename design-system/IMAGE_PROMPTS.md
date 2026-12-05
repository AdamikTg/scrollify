# Scrollify — Image Generation Bible & Prompt Catalog (`IMAGE_PROMPTS.md`)

> **Target Platform:** Google AI Studio — Playground (`https://aistudio.google.com/prompts/new_chat`)  
> **Preferred Parameters (from `промпт.md`):**
> - **Model:** `Nano Banana 2.1` *(Check actual availability in Playground; if renamed or temporarily unavailable in your region/account, select the highest-capability available Gemini Native Image / Imagen 4 / Nano Banana variant — never fabricate nonexistent toggles.)*
> - **Resolution:** `4K` (archive master 4K files under `assets-masters/`, then export optimized WebP/PNG assets into the app `frontend/assets/` — **never ship raw 4K files directly to the Telegram Mini App!**)
> - **Aspect Ratio:** `1:1` (default for mascot, logo, icons, badges, items, and educational square illustrations; override only if explicitly noted).
> - **Thinking Level:** `High` (when exposed by the selected model).
> - **Image Search:** `ON` only when referencing real-world cultural/everyday objects for educational illustrations; keep `OFF` when generating pure brand mascot/accessory/icon consistency runs so external photos never pollute the flat-vector style.

---

## 1. Master System Instructions (Paste into Google AI Studio System Instructions)

Copy and paste the exact block below into Google AI Studio **System Instructions** before generating any Scrollify asset:

```text
You are the Lead Brand Illustrator for Scrollify, a calm, friendly, Apple-inspired mobile language-learning app whose signature mascot is an original cartoon Capybara.

STRICT VISUAL BIBLE (NON-NEGOTIABLE):
1. ART STYLE: Clean modern flat 2D vector illustration with soft rounded geometric shapes, subtle flat-cel tonal shading, and smooth rounded specular pill highlights.
2. ZERO HARSH BLACK OUTLINES: Never use black outlines (#000000) or sketchy ink strokes. Define silhouettes cleanly with soft color fills and warm chestnut-brown (#A36A3E) subtle shadow contours where needed.
3. FORBIDDEN STYLES: Never generate photorealistic fur, noisy painterly textures, glossy 3D Pixar/Blender plastic renders, anime eyes, chibi clutter, neon purple/indigo gradients, or text/letters inside images unless explicitly requested.
4. LOCKED CAPYBARA PALETTE:
   - Fur Primary: Warm caramel brown #C68B59
   - Fur Shadow / Inner Ear / Soft Contours / Toe Ticks: Warm chestnut #A36A3E
   - Snout Oval Patch & Belly Oval: Soft warm cream #F5E2CC
   - Eyes, Nose Bean & Gentle Smile: Deep warm espresso #2B1E17 (never stark black)
   - Cheek Blush Ovals: Warm peach #F2A490
   - Specular Pill Sheen Highlights: Soft golden caramel #E2B486
   - Brand Accent Blue (water, clothing, accents): Calm steel-sky blue #557DB5 (highlight #BCE1FA)
   - Citrus / Oranges Accent: Warm tangerine #F08A24 (leaf #2EA043)
5. LOCKED CAPYBARA ANATOMY (SINGLE CONSISTENT CHARACTER):
   - Rounded square-oval boxy capybara head seamlessly flowing into a cozy pear-bean seated torso.
   - Broad flat-topped rectangular-oval cream snout patch (#F5E2CC) with a rounded espresso bean nose (soft lighter oval sheen) and clean centered "w"-shaped gentle smile.
   - Expressive warm espresso oval eyes (#2B1E17) with two crisp white circular specular catchlights (one larger top-right, one tiny bottom-left).
   - Two small rounded semi-circle ears perched high on top of the head (#C68B59 outer, #A36A3E inner).
   - Horizontal peach oval cheek blushes (#F2A490) below the eyes; cream oval belly patch (#F5E2CC).
   - Four short stubby rounded paws with three tiny chestnut (#A36A3E) toe lines.
6. REFERENCE LOCKING: Whenever a previously approved Capybara reference image is attached, match its exact face proportions, fur hex hues, snout patch shape, eye style, and shading weight 100% so every output reads as the exact same character.
7. COMPOSITING & FRAMING: Keep generous safe margin (~12% padding) inside the 1:1 square canvas so nothing crops at edges. For standalone characters, accessories, toys, icons, and badges, isolate cleanly on a solid pure white (#FFFFFF) or true transparent background with zero drop shadows on the floor unless explicitly specified.
```

---

## 2. Core Brand Masters (Generate & Lock First!)

> **Workflow:** Generate `capybara_master` first, approve it, and attach it as an image reference for ALL subsequent mascot, stage, emotion, mood, and promo generations.

### 2.1 Capybara Master Reference (`capybara_master`)
- **Output Path:** `frontend/assets/pet/capybara_master.png` (optimized `512×512` transparent PNG)
- **Prompt:**
  > Create the definitive master character sheet pose of the Scrollify cartoon Capybara mascot seated calmly in a friendly three-quarter front view, facing slightly left, centered with generous padding on a pure solid white background. Follow the locked Scrollify visual bible exactly: warm caramel fur (#C68B59), warm chestnut shading and subtle contour lines (#A36A3E), soft cream rectangular-oval snout patch and cream belly oval (#F5E2CC), deep espresso rounded bean nose with soft grey-brown oval sheen and clean gentle "w" smile (#2B1E17), warm espresso oval eyes with twin white circular catchlights, horizontal peach oval cheek blushes (#F2A490), small high-set rounded ears, short stubby rounded paws with three tiny chestnut toe ticks, and smooth rounded pill highlight accents (#E2B486) along the forehead and curved back. Modern flat 2D vector style, zero black outlines, no realistic fur texture, no 3D gloss, no floor shadow, no text.

### 2.2 App Icon / Pool Float Logo (`app_icon_pool_float`)
- **Reference:** Attach `capybara_master`.
- **Output Path:** `frontend/assets/brand/app_icon_pool_float.png` (export `1024px`, `512px`, `180px`, `64px`)
- **Prompt:**
  > Square 1:1 mobile app icon logo for Scrollify showing the exact same cartoon Capybara from the reference image viewed STRICTLY 90-degrees top-down (bird's-eye overhead camera). The cute cartoon capybara lies relaxed on its back on a transparent icy-white/pale-blue ribbed inflatable pool swimming mattress (clearly inflated rectangular pillow headrest bolster at top and vertical translucent air-chamber ribs — explicitly an inflatable pool float mattress, NOT a wooden or beach lounge chair). Relaxed slightly anthropomorphic chill pose: front stubby paws tucked cozily behind its head, hind paws resting near the bottom of the float, happy closed "^ ^" eyes, peach blush cheeks (#F2A490), cream belly oval (#F5E2CC), unmistakably a cute cartoon animal (never a human in a costume). Surrounded by solid calm brand blue water (#557DB5) with minimalist concentric rounded wave arc lines in pale sky blue (#BCE1FA). Clean flat 2D vector app icon, bold legible silhouette even at 32px, zero text, no realistic water photos or heavy 3D gloss.

---

## 3. Eight Pet Growth Stages (`stage_1` – `stage_8`)

> **Reference:** Always attach `capybara_master` + the previous stage for smooth anatomical progression. All 8 stages use a **strictly consistent front-facing centered seated pose** so `head`, `eyes`, and `neck` accessories composite cleanly onto the `content/economy.json` anchors! Isolate on pure white/transparent background, zero floor shadow.

| Stage | File Path | Prompt (Attach `capybara_master`) |
| :---: | :--- | :--- |
| **1** | `frontend/assets/pet/stages/stage_1.png` | **Baby Capy (Stage 1/8):** Front-facing centered seated baby version of the exact reference Capybara. Extra-tiny, ultra-chubby round bean body, disproportionately large adorable rounded head (1.2:1 head-to-body ratio), slightly bigger innocent sparkling espresso eyes, tiny stubby ears and paws, soft warm caramel (#C68B59) and cream snout/belly (#F5E2CC). Keep head centered horizontally (50% X) for accessory alignment. Pure transparent/white background, flat 2D vector, no shadow, no text. |
| **2** | `frontend/assets/pet/stages/stage_2.png` | **Curious Pup (Stage 2/8):** Front-facing centered seated young pup version of the exact reference Capybara, slightly taller and less spherical than Stage 1, ears perked attentively, one tiny front paw lightly lifted toward its cream belly in cheerful curiosity, bright friendly eyes, exact locked palette (#C68B59, #A36A3E, #F5E2CC, #F2A490, #2B1E17). Centered symmetrically on pure transparent/white background, flat 2D vector, no shadow. |
| **3** | `frontend/assets/pet/stages/stage_3.png` | **Playful Explorer (Stage 3/8):** Front-facing centered seated playful young Capybara matching the reference character. Balanced rounded torso, lively attentive posture, wide warm smile, bright peach cheeks, crisp chestnut toe ticks and smooth forehead/shoulder pill highlights (#E2B486). Centered cleanly for accessory compositing, flat 2D vector, pure transparent/white background, no shadow. |
| **4** | `frontend/assets/pet/stages/stage_4.png` | **Young Learner (Stage 4/8):** Front-facing centered seated juvenile Capybara matching the reference character. Clearer signature broad boxy-rounded capybara snout, upright confident sit, front paws resting neatly beside cream belly oval, warm focused expression. Centered cleanly on pure transparent/white background, flat 2D vector, no shadow. |
| **5** | `frontend/assets/pet/stages/stage_5.png` | **Teen Capy (Stage 5/8):** Front-facing centered seated adolescent Capybara matching the reference character. Slightly broader cozy shoulders, fuller pear-bean silhouette, calm self-assured friendly smile, refined chestnut shading contours (#A36A3E). Centered symmetrically on pure transparent/white background, flat 2D vector, no shadow. |
| **6** | `frontend/assets/pet/stages/stage_6.png` | **Confident Traveler (Stage 6/8):** Front-facing centered seated near-adult Capybara matching the reference character. Plump balanced adult-like proportions emerging, serene poised posture, warm calm gaze, crisp pill highlights along brow and sides. Centered cleanly on pure transparent/white background, flat 2D vector, no shadow. |
| **7** | `frontend/assets/pet/stages/stage_7.png` | **Wise Companion (Stage 7/8):** Front-facing centered seated mature adult Capybara matching the reference character. Full cozy plush pear-bean silhouette, subtle adorable tiny caramel crown fur tuft between ears, warm wise zen half-smile, gentle relaxed paws. Centered cleanly on pure transparent/white background, flat 2D vector, no shadow. |
| **8** | `frontend/assets/pet/stages/stage_8.png` | **Grand Master Capy (Stage 8/8):** Front-facing centered seated fully grown majestic cozy adult Capybara matching the reference character. Iconic plump serene silhouette, rich warm caramel (#C68B59) with clean chestnut contour depth (#A36A3E), soft golden pill sheen (#E2B486), radiant calm smile, poised dignified relaxed sit. Centered cleanly for accessory compositing, pure transparent/white background, flat 2D vector, no shadow. |

---

## 4. Seven Pet Emotional States (`emotions/`)

> **Reference:** Attach `capybara_master`. Same centered seated silhouette, expressive face/posture tweaks only. Output `frontend/assets/pet/emotions/<key>.png` (`512×512` transparent PNG).

| Emotion | File Path | Prompt (Attach `capybara_master`) |
| :--- | :--- | :--- |
| `calm` | `frontend/assets/pet/emotions/calm.png` | Exact reference Capybara seated front-facing in a calm, peaceful baseline mood: steady warm espresso oval eyes with twin catchlights, gentle relaxed "w" smile, resting paws, soft peach blush (#F2A490). Flat 2D vector, pure transparent/white background, no text. |
| `happy` | `frontend/assets/pet/emotions/happy.png` | Exact reference Capybara bursting with warm joy: arched happy closed "^ ^" eyes, cheerful open friendly smile, stubby front paws raised slightly in a celebratory bounce, glowing peach cheeks (#F2A490), two tiny subtle warm gold sparkle stars (#F08A24) floating gently near ears. Flat 2D vector, pure transparent/white background, no text. |
| `content` | `frontend/assets/pet/emotions/content.png` | Exact reference Capybara in blissful cozy contentment (like a warm spa afternoon): serene half-lidded curved peaceful eyes, soft satisfied smile, tucked front paws resting cozily on cream belly (#F5E2CC), rosy warm peach cheeks. Flat 2D vector, pure transparent/white background, no text. |
| `sleepy` | `frontend/assets/pet/emotions/sleepy.png` | Exact reference Capybara feeling gently sleepy: heavy droopy half-closed eyelids, relaxed slightly slumped cozy shoulders, tiny cute rounded "o" yawn on the cream snout, two tiny soft steel-blue (#557DB5) stylized "z" bubbles drifting softly upward near right ear. Non-sad, ultra-cozy flat 2D vector, pure transparent/white background. |
| `curious` | `frontend/assets/pet/emotions/curious.png` | Exact reference Capybara looking genuinely curious and intrigued: head gently tilted 7 degrees to the right, wide sparkling espresso eyes, one tiny raised chestnut brow accent, left front paw raised slightly near chin in thoughtful interest. Flat 2D vector, pure transparent/white background, no text. |
| `surprised` | `frontend/assets/pet/emotions/surprised.png` | Exact reference Capybara pleasantly surprised: wide round sparkling eyes, ears perked straight upward, small surprised rounded "o" mouth, both tiny front paws lifted happily in wonder. Flat 2D vector, pure transparent/white background, no text. |
| `sad` | `frontend/assets/pet/emotions/sad.png` | Exact reference Capybara gently missing its friend (mildly sad, NEVER sick or pathetic): slightly downturned soft brows, glistening warm eyes, small gentle frown on cream snout, paws tucked closely together. Warm empathetic flat 2D vector, pure transparent/white background, no text. |

---

## 5. Five Daily Mood Check-In Capybaras (`moods/`)

> **Reference:** Attach `capybara_master`. Centered portrait bust/full-seat designed to shine inside Headspace's calm `80%+` negative space mood selector (`256×256` transparent PNG).

| Mood | File Path | Prompt (Attach `capybara_master`) |
| :--- | :--- | :--- |
| `ideal` | `frontend/assets/pet/moods/ideal.png` | Joyful radiant portrait of the exact reference Capybara beaming with peak energy: arched happy "^ ^" eyes, big sunny smile, peach blush cheeks, three minimal warm gold (#F08A24) 4-point sparkles haloing gently above its head. Flat 2D vector, pure transparent/white background, no text. |
| `good` | `frontend/assets/pet/moods/good.png` | Warm steady happy portrait of the exact reference Capybara: bright friendly open eyes, relaxed confident smile, upright ears, calm approachable warmth. Flat 2D vector, pure transparent/white background, no text. |
| `tired` | `frontend/assets/pet/moods/tired.png` | Cozy tired portrait of the exact reference Capybara: heavy relaxed eyelids, gentle mid-yawn rounded mouth, head leaning softly on one stubby paw, calm comforting tone. Flat 2D vector, pure transparent/white background, no text. |
| `angry` | `frontend/assets/pet/moods/angry.png` | Cute grumpy-frustrated portrait of the exact reference Capybara: softly furrowed warm chestnut brows, puffed-out peachy cheeks, tiny scrunched pout, one miniature flat cartoon steam puff above ear — charming and validating, never scary. Flat 2D vector, pure transparent/white background, no text. |
| `bad` | `frontend/assets/pet/moods/bad.png` | Gentle downcast portrait of the exact reference Capybara curled slightly inward with soft empathetic eyes and a tiny curved cloud puff in pale blue-grey (#BCE1FA) floating calmly above. Warm, supportive, non-clinical flat 2D vector, pure transparent/white background, no text. |

---

## 6. Paywall & Empty-State Promo Poses

> **Reference:** Attach `capybara_master`.

1. **Paywall Invite Pose (`frontend/assets/pet/capybara_paywall_invite.png`):**
   > Warm charming front-facing illustration of the exact reference Scrollify Capybara leaning slightly forward with both short stubby front paws outstretched invitingly toward the viewer, big friendly smile, warm sparkling eyes, rosy peach cheeks (#F2A490), and two tiny floating citrus-gold sparkles (#F08A24) beside its paws. Friendly, calm, respectful invitation (never begging or frantic). Clean flat 2D vector matching locked hex palette, pure transparent/white background, no text.
2. **Empty Saved State Pose (`frontend/assets/pet/capybara_saved_empty.png`):**
   > Gentle curious illustration of the exact reference Scrollify Capybara seated calmly while holding a small rounded sky-blue bookmark card (#557DB5) with both stubby front paws, slight inquisitive head tilt, friendly encouraging smile. Clean flat 2D vector, pure transparent/white background, no shadow, no text.

---

## 7. Eleven Pet Shop Accessories & Toys (`frontend/assets/pet/items/`)

> **CRITICAL COMPOSITING RULE:** Every item MUST be rendered standalone (NO capybara inside the image!) in **front-facing 2D orthographic alignment**, centered cleanly on its natural anchor pivot on a **pure transparent/white background**, matching the exact Scrollify flat-vector line-free style (`no black outlines, rounded forms, soft pill highlights`). Export at `256×256` transparent PNG.

### 7.1 Accessories — 3 Compatible Slots (`head`, `eyes`, `neck`)
| ID | Slot | File Path | Prompt |
| :--- | :---: | :--- | :--- |
| `acc_yuzu_hat` | `head` | `frontend/assets/pet/items/acc_yuzu_hat.png` | Standalone flat 2D vector cute round glossy-free tangerine/yuzu orange (#F08A24) with one fresh rounded green leaf (#2EA043) and tiny soft highlight pill on top-left, designed to perch centered on a cartoon capybara's head. Zero black outlines, centered on transparent/white background, no text. |
| `acc_bucket_hat` | `head` | `frontend/assets/pet/items/acc_bucket_hat.png` | Standalone flat 2D vector cozy rounded bucket hat in signature Scrollify steel-blue (#557DB5) with a soft pale-blue (#BCE1FA) band stripe and gently sloping brim, front-facing view sized to sit cleanly atop a round capybara head. Zero black outlines, centered on transparent/white background, no text. |
| `acc_grad_cap` | `head` | `frontend/assets/pet/items/acc_grad_cap.png` | Standalone flat 2D vector playful rounded academic graduation mortarboard cap in deep steel-blue (#3B5D8F / #557DB5) with a warm golden-orange (#F08A24) tassel draping softly to the right, front-facing view with rounded friendly corners. Zero black outlines, centered on transparent/white background, no text. |
| `acc_sun_glasses` | `eyes` | `frontend/assets/pet/items/acc_sun_glasses.png` | Standalone flat 2D vector stylish rounded poolside sunglasses, front-facing symmetrical horizontal alignment: thick warm cream/espresso rounded frames (#2B1E17) with calm tinted blue-slate lenses (#557DB5) and subtle crisp diagonal pale-blue shine pills (#BCE1FA). Zero black outlines, centered on transparent/white background. |
| `acc_round_glasses` | `eyes` | `frontend/assets/pet/items/acc_round_glasses.png` | Standalone flat 2D vector minimalist round scholarly reading glasses, front-facing symmetrical horizontal alignment: clean rounded warm espresso-gold rims (#A36A3E / #2B1E17) with translucent pale-blue lens glint (#BCE1FA, mostly clear center so capybara eyes remain clearly visible underneath). Zero black outlines, centered on transparent/white background. |
| `acc_blue_scarf` | `neck` | `frontend/assets/pet/items/acc_blue_scarf.png` | Standalone flat 2D vector cozy knitted neck scarf in signature Scrollify blue (#557DB5) with soft pale-blue (#BCE1FA) stripes and one neat short draped tail hanging softly to the right, curved softly to wrap a round capybara neck. Zero black outlines, centered on transparent/white background. |
| `acc_bowtie` | `neck` | `frontend/assets/pet/items/acc_bowtie.png` | Standalone flat 2D vector crisp cute symmetrical rounded bow tie in warm citrus orange (#F08A24) with subtle darker tangerine center knot shading and a tiny pill highlight, front-facing for neck placement. Zero black outlines, centered on transparent/white background. |

### 7.2 Toys — 2 Floor Spots (`toy_left`, `toy_right`)
| ID | File Path | Prompt |
| :--- | :--- | :--- |
| `toy_rubber_duck` | `frontend/assets/pet/items/toy_rubber_duck.png` | Standalone flat 2D vector adorable chubby yellow rubber bath duck (#FFD24C) with rounded orange beak (#F08A24), warm espresso dot eye (#2B1E17), and soft rounded highlight pill, facing slightly inward. Zero black outlines, Scrollify visual bible style, centered on transparent/white background, no shadow. |
| `toy_orange_ball` | `frontend/assets/pet/items/toy_orange_ball.png` | Standalone flat 2D vector cheerful soft beach ball with alternating warm tangerine (#F08A24), soft cream (#F5E2CC), and calm Scrollify blue (#557DB5) curved panels plus rounded cream button center. Zero black outlines, centered on transparent/white background, no shadow. |
| `toy_mini_book` | `frontend/assets/pet/items/toy_mini_book.png` | Standalone flat 2D vector cozy closed pocket dictionary notebook tilted at a friendly angle: Scrollify blue cover (#557DB5), soft cream rounded pages (#F5E2CC), tiny orange ribbon bookmark (#F08A24), zero text letters on cover (just a minimal cream geometric emblem). Zero black outlines, centered on transparent/white background. |
| `toy_paper_boat` | `frontend/assets/pet/items/toy_paper_boat.png` | Standalone flat 2D vector charming origami paper boat in crisp sky blue (#557DB5) and icy pale-blue fold facets (#BCE1FA) with clean rounded origami corners. Zero black outlines, centered on transparent/white background, no shadow. |

---

## 8. Eight Custom Illustrated Achievements (`frontend/assets/achievements/`)

> **Visual Standard:** Inspired by **Duolingo** & **Ozon** collectible badges — cohesive rounded squircle/medallion composition, rich cheerful flat-vector colors, crisp silhouettes readable at `64×64px`, **zero emojis, zero text inside the artwork**. Export `256×256` transparent PNG.

| ID | Title (RU / EN) | File Path | Prompt |
| :--- | :--- | :--- | :--- |
| `novice` | Новичок / First Steps | `frontend/assets/achievements/novice.png` | Collectible flat 2D vector mobile app achievement badge (Duolingo/Ozon craft quality): a fresh vibrant green sprout leaf (#2EA043) growing cleanly out of a tilted rounded sky-blue flashcard (#557DB5) set over a soft circular pale-blue medallion (#EDF3FA) with subtle gold rim highlight. Zero black outlines, zero text, centered on transparent/white background. |
| `scroller` | Скроллер / Scroller | `frontend/assets/achievements/scroller.png` | Collectible flat 2D vector achievement badge: three neatly fanned rounded learning cards in Scrollify blue (#557DB5), cream (#F5E2CC), and warm orange (#F08A24) with crisp upward breeze swoosh arcs on a soft circular badge backing. Zero black outlines, zero text, centered on transparent/white background. |
| `checkpoint` | Чекпоинт / Checkpoint | `frontend/assets/achievements/checkpoint.png` | Collectible flat 2D vector achievement badge: a cheerful golden-orange pennant flag (#F08A24) planted neatly atop a chunky rounded Scrollify blue bookmark ribbon (#557DB5) inside a soft circular emblem. Zero black outlines, zero text, centered on transparent/white background. |
| `bookworm` | Заучка / Bookworm | `frontend/assets/achievements/bookworm.png` | Collectible flat 2D vector achievement badge: a neat joyful stack of three thick rounded books in Scrollify blue (#557DB5), mint green (#2EA043), and warm cream (#F5E2CC) crowned with cute round tortoiseshell reading glasses on a circular emblem. Zero black outlines, zero text, centered on transparent/white background. |
| `caring_owner` | Заботливый хозяин / Caring Owner | `frontend/assets/achievements/caring_owner.png` | Collectible flat 2D vector achievement badge: a plump ripe tangerine orange (#F08A24) with fresh green leaf (#2EA043) cradled warmly by a soft coral-peach heart emblem (#F2A490) inside a calm cream-and-blue circular medallion. Zero black outlines, zero text, centered on transparent/white background. |
| `flawless` | Безупречно / Flawless | `frontend/assets/achievements/flawless.png` | Collectible flat 2D vector achievement badge: a gleaming rounded 5-point golden-orange star medallion (#F08A24 / #FFD24C) framed by two clean Scrollify blue victory ribbon tails (#557DB5) and two subtle crisp white diamond sparkles. Zero black outlines, zero text, centered on transparent/white background. |
| `word_expert` | Знаток / Word Expert | `frontend/assets/achievements/word_expert.png` | Collectible flat 2D vector achievement badge: an open flat-vector illustrated book (#557DB5 cover, #F5E2CC pages) releasing two crisp colorful floating dialogue speech bubbles (sky blue & warm orange) over a soft circular backing. Zero black outlines, zero text, centered on transparent/white background. |
| `language_master` | Мастер языка / Language Master | `frontend/assets/achievements/language_master.png` | Collectible flat 2D vector achievement badge: a prestigious yet friendly royal-blue scholar mortarboard cap (#557DB5) with golden tassel (#F08A24) framed symmetrically by two stylized green laurel twigs (#2EA043) on a soft medallion crest. Zero black outlines, zero text, centered on transparent/white background. |

---

## 9. Five Chunky Cartoon Bottom Navigation Icons (`frontend/assets/icons/`)

> **Visual Standard:** Chunky, joyful, multi-color flat-vector cartoon icons inspired by the Duolingo bottom bar reference (`media_1796398078572_fe0973cd.png`), explicitly designed to shine at **`26×26px`** inside the **Muse floating full-capsule pill bar** (low-chroma active pill underneath). Bold silhouettes, zero tiny details, zero black outlines, zero text. Export `128×128` transparent PNG.

| Tab | File Path | Prompt |
| :--- | :--- | :--- |
| **1. Лента / Feed** | `frontend/assets/icons/tab_feed.png` | Chunky playful flat 2D vector mobile tab bar icon (Duolingo icon simplicity, readable at 26px): two stacked rounded vertical swipe cards — front card bright Scrollify blue (#557DB5) with a warm cream horizontal highlight strip (#F5E2CC), peeking back card in cheerful tangerine orange (#F08A24) with a tiny crisp upward shine dot. Bold geometric silhouette, zero black outlines, centered with 10% padding on transparent/white background. |
| **2. Материалы / Topics** | `frontend/assets/icons/tab_materials.png` | Chunky playful flat 2D vector mobile tab bar icon (readable at 26px): a mini 3-node radial constellation — one larger center circle in Scrollify blue (#557DB5) linked by short thick rounded pale-blue stems (#BCE1FA) to a warm orange satellite circle (#F08A24) top-right and fresh green satellite circle (#2EA043) bottom-left. Bold friendly silhouette, zero black outlines, transparent/white background. |
| **3. Питомцы / Pets** | `frontend/assets/icons/tab_pets.png` | Chunky playful flat 2D vector mobile tab bar icon (readable at 26px, attach `capybara_master`): ultra-cute simplified symmetrical head icon of the Scrollify Capybara mascot — warm caramel rounded head (#C68B59), two tiny high ears, cream snout patch (#F5E2CC), espresso dot eyes & nose (#2B1E17), rosy peach cheeks (#F2A490). Bold clean silhouette, zero black outlines, transparent/white background. |
| **4. Сохранённое / Saved** | `frontend/assets/icons/tab_saved.png` | Chunky playful flat 2D vector mobile tab bar icon (readable at 26px): plump rounded notched bookmark ribbon in vibrant warm golden-orange (#F08A24) with a clean sky-blue corner fold accent (#557DB5) and one rounded pill specular highlight. Bold clean silhouette, zero black outlines, transparent/white background. |
| **5. Профиль / Profile** | `frontend/assets/icons/tab_profile.png` | Chunky playful flat 2D vector mobile tab bar icon (readable at 26px): friendly rounded bust silhouette medallion in calm Scrollify blue (#557DB5) with soft cream inner head-and-shoulders emblem (#F5E2CC) and subtle mint-green accent rim highlight (#2EA043). Bold geometric warmth, zero black outlines, transparent/white background. |

---

## 10. Sixteen Educational & Topic Illustrations (`frontend/assets/illustrations/`)

> **Dual-Use System Architecture:** These 16 square (`1:1`) flat-vector illustrations match the **16 non-root topics** in `content/ru_en/topics.json` (6 Tier-1 hubs + 10 Tier-2 subtopics) AND power `image_guess_mcq` / `image_guess_input` educational feed cards in both `ru_en` and `en_ru` directions.  
> **Consistent Framing:** Clean centered object/mini-scene inside a calm `1:1` frame on pure white/soft `#F5F8FC` background (no text labels, no black outlines, harmonized `#557DB5`, `#F08A24`, `#2EA043`, `#C68B59`, `#F5E2CC` palette). Export `512×512` optimized WebP/PNG.

| # | Topic / Key | File Path | Prompt |
| :---: | :--- | :--- | :--- |
| **1** | `family` | `frontend/assets/illustrations/family.png` | Flat 2D vector cozy educational illustration representing Family: a warm stylized minimalist house silhouette in cream (#F5E2CC) with terracotta-orange roof (#F08A24) and two cheerful rounded hearts floating gently above a welcoming Scrollify blue doorway (#557DB5). Zero black outlines, zero text, centered 1:1 composition. |
| **2** | `friends` | `frontend/assets/illustrations/friends.png` | Flat 2D vector cozy educational illustration representing Friends: two clinking ceramic coffee mugs in Scrollify blue (#557DB5) and warm tangerine (#F08A24) with gentle cream steam curls forming a playful sparkle between them. Zero black outlines, zero text, centered 1:1 composition. |
| **3** | `appearance` | `frontend/assets/illustrations/appearance.png` | Flat 2D vector clean educational illustration representing Appearance: a charming rounded handheld vanity mirror in warm caramel-wood frame (#C68B59) with soft icy-blue reflective glass sheen (#BCE1FA) and two tiny shine sparkles. Zero black outlines, zero text, centered 1:1 composition. |
| **4** | `personality` | `frontend/assets/illustrations/personality.png` | Flat 2D vector friendly educational illustration representing Personality: a luminous warm yellow-orange lightbulb (#F08A24) cradling a soft smiling sun/heart spark inside a calm pale-blue glow ring (#BCE1FA). Zero black outlines, zero text, centered 1:1 composition. |
| **5** | `clothing` | `frontend/assets/illustrations/clothing.png` | Flat 2D vector crisp educational illustration representing Clothing: a neatly folded cozy knitted sweater in Scrollify blue (#557DB5) with cream collar stripe (#F5E2CC) and a small tangerine scarf corner peeking beside it. Zero black outlines, zero text, centered 1:1 composition. |
| **6** | `daily_life` | `frontend/assets/illustrations/daily_life.png` | Flat 2D vector calm educational illustration representing Daily Life: a retro-modern rounded bedside alarm clock in Scrollify blue (#557DB5) and cream face (#F5E2CC) with warm orange bells (#F08A24) beside a small rising morning sun arc. Zero black outlines, zero text, centered 1:1 composition. |
| **7** | `objects` | `frontend/assets/illustrations/objects.png` | Flat 2D vector crisp educational illustration representing Everyday Objects: a neat compact travel backpack in Scrollify blue (#557DB5) with caramel leather trim (#C68B59), a tiny cream notebook corner, and brass-orange zipper tab (#F08A24). Zero black outlines, zero text, centered 1:1 composition. |
| **8** | `materials` | `frontend/assets/illustrations/materials.png` | Flat 2D vector clean educational illustration representing Materials: three harmoniously stacked rounded geometric sample swatches — warm natural wood grain block (#C68B59), translucent pale-blue glass prism (#BCE1FA), and soft folded cream wool fabric (#F5E2CC). Zero black outlines, zero text, centered 1:1 composition. |
| **9** | `food` | `frontend/assets/illustrations/food.png` | Flat 2D vector appetizing educational illustration representing Food & Drinks: a crisp golden croissant (#C68B59 / #F08A24), a fresh red-coral apple with green leaf (#2EA043), and a ceramic cream bowl arranged neatly on a soft pale-blue tabletop oval. Zero black outlines, zero text, centered 1:1 composition. |
| **10** | `cafe_dining` | `frontend/assets/illustrations/cafe_dining.png` | Flat 2D vector cozy educational illustration representing Cafes & Cooking: a charming porcelain latte cup with minimalist cream foam leaf art on a Scrollify blue saucer (#557DB5) paired with a rounded bakery tart on a small plate. Zero black outlines, zero text, centered 1:1 composition. |
| **11** | `travel` | `frontend/assets/illustrations/travel.png` | Flat 2D vector cheerful educational illustration representing Travel: a rounded hardshell rolling suitcase in Scrollify blue (#557DB5) with warm caramel handle (#C68B59) and two colorful geometric travel stickers (tangerine sun & green mountain, zero text). Zero black outlines, zero text, centered 1:1 composition. |
| **12** | `transport_city` | `frontend/assets/illustrations/transport_city.png` | Flat 2D vector crisp educational illustration representing Transport & City: a sleek friendly rounded city commuter train front/three-quarter view in Scrollify blue (#557DB5) and cream (#F5E2CC) with warm orange headlight dots on a minimal curved track line. Zero black outlines, zero text, centered 1:1 composition. |
| **13** | `trips_stays` | `frontend/assets/illustrations/trips_stays.png` | Flat 2D vector welcoming educational illustration representing Trips & Stays: a classic rounded hotel brass key (#F08A24) attached to a sleek Scrollify blue luggage tag (#557DB5) resting beside a tiny folded cream towel pillow. Zero black outlines, zero text, centered 1:1 composition. |
| **14** | `grammar` | `frontend/assets/illustrations/grammar.png` | Flat 2D vector crisp educational illustration representing Core Grammar: three interlocking rounded puzzle blocks in Scrollify blue (#557DB5), soft cream (#F5E2CC), and fresh green (#2EA043) fitting seamlessly together in balanced harmony. Zero black outlines, zero text, centered 1:1 composition. |
| **15** | `tenses_verbs` | `frontend/assets/illustrations/tenses_verbs.png` | Flat 2D vector clean educational illustration representing Tenses & Verbs: a friendly rounded hourglass in warm caramel wood (#C68B59), icy glass (#BCE1FA), and flowing golden-orange sand (#F08A24) with a subtle circular forward arrow arc in Scrollify blue (#557DB5). Zero black outlines, zero text, centered 1:1 composition. |
| **16** | `modals_clauses` | `frontend/assets/illustrations/modals_clauses.png` | Flat 2D vector clean educational illustration representing Modals & Clauses: a balanced pair of rounded linked speech-bridge arcs connecting a Scrollify blue circle (#557DB5) and a warm orange circle (#F08A24) with tiny crisp sparkle dots. Zero black outlines, zero text, centered 1:1 composition. |

---

## 11. Post-Generation Optimization Pipeline (Never Ship Raw 4K!)

1. **Archive Masters:** Save untouched Google AI Studio `4K` outputs in a non-deployed archive folder (`assets-masters/`).
2. **Alpha Background Removal:** For all pet stages, emotions, moods, accessories, toys, tab icons, and achievements, remove solid `#FFFFFF` backgrounds cleanly with anti-aliased edge feathering (`1px` defringe so dark mode `#000000` never shows white halos!).
3. **Production Downscaling & Compression (Target `< 45 KB` per asset):**
   - App Logo: `512×512` PNG/WebP (`frontend/assets/brand/`).
   - Capybara Stages & Emotions: `512×512` WebP (with PNG fallback), centered strictly on the anchor box.
   - Moods, Accessories, Toys, Achievements: `256×256` WebP/PNG.
   - Bottom Nav Cartoon Icons: `128×128` PNG (rendered crisp at `26×26px` on 3× Retina iPhones).
   - 16 Educational Illustrations: `512×512` WebP (`quality 84`).
4. **Dark-Mode QA Check:** Preview every exported transparent asset directly over pure `#000000` AND `#121417` to verify zero white matte fringe artifacts before committing.

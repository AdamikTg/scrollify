/**
 * Scrollify Iconography & Asset Resolver
 * - 5 Cartoon Flat-Vector Bottom Tab Bar Icons (harmonized with Muse capsule + Duolingo warmth)
 * - 3 Minimalist #557DB5 In-Card Action Icons (Audio, 3-stage Hint, Save)
 * - Smart PNG -> Custom Flat-Vector SVG Fallback for assets currently generating in Google AI Studio
 */

export const CARD_ACTION_ICONS = {
  audio: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" fill="currentColor" opacity="0.16"/><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>`,
  hint: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.74V16a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-1.26A7 7 0 0 0 12 2z" fill="currentColor" opacity="0.14"/><path d="M12 2a7 7 0 0 0-4 12.74V16a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-1.26A7 7 0 0 0 12 2z"/></svg>`,
  save: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>`,
  saveFilled: `<svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>`,
};

// Chunky, friendly cartoon flat-vector tab icons (matching user's Duolingo tabbar reference!)
export const CARTOON_TAB_SVGS = {
  feed: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="7" y="4" width="18" height="24" rx="5.5" fill="#92B8E8"/>
    <rect x="5" y="7" width="18" height="22" rx="5.5" fill="#557DB5"/>
    <path d="M12 14.5C12 13.6 13 13 13.8 13.5L18.2 16.3C18.9 16.7 18.9 17.8 18.2 18.2L13.8 21C13 21.5 12 20.9 12 20V14.5Z" fill="#FFFFFF"/>
    <circle cx="24" cy="9" r="3" fill="#F08A24"/>
  </svg>`,
  materials: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <line x1="16" y1="16" x2="8.5" y2="9.5" stroke="#8FB0DB" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="16" y1="16" x2="24" y2="10" stroke="#8FB0DB" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="16" y1="16" x2="10" y2="24.5" stroke="#8FB0DB" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="16" y1="16" x2="23.5" y2="23.5" stroke="#8FB0DB" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="8.5" cy="9.5" r="4" fill="#34B369"/>
    <circle cx="24" cy="10" r="3.6" fill="#F08A24"/>
    <circle cx="10" cy="24.5" r="3.5" fill="#7FA6DE"/>
    <circle cx="23.5" cy="23.5" r="3.5" fill="#F2856D"/>
    <circle cx="16" cy="16" r="5.5" fill="#557DB5"/>
    <circle cx="14.5" cy="14.5" r="1.4" fill="#FFFFFF" opacity="0.65"/>
  </svg>`,
  pet: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <circle cx="9.5" cy="9.5" r="3.5" fill="#A36A3E"/>
    <circle cx="22.5" cy="9.5" r="3.5" fill="#A36A3E"/>
    <rect x="5" y="8" width="22" height="19" rx="9.5" fill="#C68B59"/>
    <rect x="10.5" y="14.5" width="11" height="9.5" rx="4.8" fill="#F5E2CC"/>
    <ellipse cx="16" cy="17.5" rx="2.6" ry="1.8" fill="#2B1E17"/>
    <path d="M16 19.3V21.2M14 21.2C14.8 22.1 17.2 22.1 18 21.2" stroke="#2B1E17" stroke-width="1.4" stroke-linecap="round"/>
    <circle cx="10.5" cy="14.5" r="1.6" fill="#2B1E17"/>
    <circle cx="21.5" cy="14.5" r="1.6" fill="#2B1E17"/>
    <ellipse cx="9" cy="17.5" rx="2" ry="1.2" fill="#F2A490"/>
    <ellipse cx="23" cy="17.5" rx="2" ry="1.2" fill="#F2A490"/>
  </svg>`,
  saved: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M7.5 6.5C7.5 4.8 8.8 3.5 10.5 3.5H21.5C23.2 3.5 24.5 4.8 24.5 6.5V26.8C24.5 28 23.1 28.7 22.1 28L16 23.7L9.9 28C8.9 28.7 7.5 28 7.5 26.8V6.5Z" fill="#F08A24"/>
    <path d="M16 9.5L17.4 12.4L20.6 12.8L18.3 15L18.8 18.2L16 16.6L13.2 18.2L13.7 15L11.4 12.8L14.6 12.4L16 9.5Z" fill="#FFF7EB"/>
  </svg>`,
  profile: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <circle cx="16" cy="16" r="13" fill="#D5E4F7"/>
    <circle cx="16" cy="12.5" r="4.8" fill="#557DB5"/>
    <path d="M7.8 25.2C9.5 21.3 12.5 19.5 16 19.5C19.5 19.5 22.5 21.3 24.2 25.2C22 27.6 19.1 29 16 29C12.9 29 10 27.6 7.8 25.2Z" fill="#557DB5"/>
  </svg>`,
};

export function hydrateTabIcons() {
  document.querySelectorAll("[data-nav-icon]").forEach((slot) => {
    const key = slot.dataset.navIcon;
    const pngPath = `/assets/nav/tab_${key}.png`;
    const img = new Image();
    img.src = pngPath;
    img.alt = "";
    img.onload = () => {
      slot.innerHTML = "";
      slot.appendChild(img);
    };
    img.onerror = () => {
      slot.innerHTML = CARTOON_TAB_SVGS[key] || "";
    };
  });
}

// Inline SVG Data URI factory for any not-yet-generated PNG (zero emoji placeholders!)
export function buildFallbackSvgUrl(kind, key = "") {
  const svgs = {
    orange: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><circle cx='32' cy='35' r='22' fill='%23F08A24'/><circle cx='25' cy='27' r='6' fill='%23FFB55A' opacity='0.6'/><path d='M32 14 C35 6 44 6 46 13 C40 16 35 16 32 14Z' fill='%2334B369'/><rect x='30' y='8' width='4' height='8' rx='2' fill='%238A5A32'/></svg>`,
    heart: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'><path d='M24 41 C24 41 6 29.5 6 16.5 C6 10.5 10.8 6 16.5 6 C20 6 22.6 7.9 24 10.2 C25.4 7.9 28 6 31.5 6 C37.2 6 42 10.5 42 16.5 C42 29.5 24 41 24 41Z' fill='%23F26D7D'/></svg>`,
    acc_yuzu_hat: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><circle cx='40' cy='46' r='22' fill='%23F08A24'/><circle cx='33' cy='39' r='5' fill='%23FFC578' opacity='0.65'/><path d='M40 24 C45 14 58 14 58 24 C50 28 44 27 40 24Z' fill='%2334B369'/></svg>`,
    acc_bucket_hat: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 96 72'><path d='M22 44 L28 18 C30 12 66 12 68 18 L74 44 Z' fill='%23557DB5'/><ellipse cx='48' cy='46' rx='40' ry='12' fill='%237299CE'/><path d='M24 38 Q48 44 72 38' stroke='%23FFFFFF' stroke-width='3' fill='none' opacity='0.65'/></svg>`,
    acc_grad_cap: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 96 72'><polygon points='48,10 88,28 48,46 8,28' fill='%23253957'/><path d='M28 36 V50 C28 56 68 56 68 50 V36' fill='%23334E75'/><path d='M78 32 V52' stroke='%23F0B429' stroke-width='3.5' stroke-linecap='round'/><circle cx='78' cy='55' r='4.5' fill='%23F0B429'/></svg>`,
    acc_sun_glasses: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 96 44'><rect x='8' y='8' width='34' height='26' rx='12' fill='%23232A34' stroke='%23557DB5' stroke-width='4'/><rect x='54' y='8' width='34' height='26' rx='12' fill='%23232A34' stroke='%23557DB5' stroke-width='4'/><path d='M42 18 H54' stroke='%23557DB5' stroke-width='4'/><path d='M16 16 L24 16' stroke='%23FFFFFF' stroke-width='2.5' stroke-linecap='round' opacity='0.5'/><path d='M62 16 L70 16' stroke='%23FFFFFF' stroke-width='2.5' stroke-linecap='round' opacity='0.5'/></svg>`,
    acc_round_glasses: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 96 44'><circle cx='26' cy='22' r='15' fill='%23FFFFFF' fill-opacity='0.28' stroke='%238A5A32' stroke-width='3.5'/><circle cx='70' cy='22' r='15' fill='%23FFFFFF' fill-opacity='0.28' stroke='%238A5A32' stroke-width='3.5'/><path d='M41 21 Q48 17 55 21' stroke='%238A5A32' stroke-width='3.5' fill='none'/></svg>`,
    acc_blue_scarf: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 60'><rect x='14' y='12' width='72' height='20' rx='10' fill='%23557DB5'/><rect x='58' y='24' width='18' height='30' rx='7' fill='%2343699E'/><path d='M61 44 H73' stroke='%23DCE8F8' stroke-width='3' stroke-linecap='round'/><path d='M24 22 H74' stroke='%2392B8E8' stroke-width='3' stroke-linecap='round' opacity='0.6'/></svg>`,
    acc_bowtie: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 88 48'><polygon points='44,24 14,8 14,40' fill='%23F08A24'/><polygon points='44,24 74,8 74,40' fill='%23F08A24'/><circle cx='44' cy='24' r='8' fill='%23557DB5'/></svg>`,
    toy_rubber_duck: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><ellipse cx='42' cy='54' rx='24' ry='15' fill='%23FFD23F'/><circle cx='34' cy='31' r='14' fill='%23FFD23F'/><ellipse cx='20' cy='33' rx='7' ry='4.5' fill='%23F08A24'/><circle cx='30' cy='28' r='2.5' fill='%232B1E17'/><path d='M42 48 Q52 46 56 54' stroke='%23E5B01A' stroke-width='3' fill='none' stroke-linecap='round'/></svg>`,
    toy_orange_ball: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><circle cx='40' cy='40' r='26' fill='%23FFFFFF' stroke='%23E6ECF5' stroke-width='2'/><path d='M40 14 A26 26 0 0 1 66 40 L40 40 Z' fill='%23F08A24'/><path d='M40 66 A26 26 0 0 1 14 40 L40 40 Z' fill='%23557DB5'/><circle cx='40' cy='40' r='6' fill='%23FFD23F'/></svg>`,
    toy_mini_book: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><rect x='18' y='14' width='44' height='52' rx='8' fill='%23557DB5'/><rect x='24' y='14' width='4' height='52' fill='%233D6194'/><rect x='33' y='26' width='20' height='6' rx='3' fill='%23FFFFFF' opacity='0.85'/><rect x='33' y='37' width='14' height='4' rx='2' fill='%23FFFFFF' opacity='0.55'/><path d='M48 14 V28 L52 24 L56 28 V14 Z' fill='%23F08A24'/></svg>`,
    toy_paper_boat: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><polygon points='40,18 58,46 22,46' fill='%238DB4E6'/><polygon points='12,46 68,46 58,62 22,62' fill='%23557DB5'/></svg>`,
    badge: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><circle cx='40' cy='40' r='32' fill='%23E8F1FC' stroke='%23557DB5' stroke-width='4'/><path d='M40 20 L45 32 L58 33 L48 42 L51 55 L40 48 L29 55 L32 42 L22 33 L35 32 Z' fill='%23F08A24'/></svg>`,
    topic: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><circle cx='32' cy='32' r='24' fill='%23E7EFF9'/><circle cx='32' cy='32' r='11' fill='%23557DB5'/></svg>`,
  };
  const raw = svgs[key] || svgs[kind] || svgs.topic;
  return `data:image/svg+xml;utf8,${raw}`;
}

export function attachSafeImgFallback(imgEl, fallbackKind, fallbackKey = "") {
  if (!imgEl) return;
  imgEl.onerror = () => {
    imgEl.onerror = null;
    if (fallbackKind === "mascot") {
      imgEl.src = "/assets/mascot/capybara_master.png";
    } else {
      imgEl.src = buildFallbackSvgUrl(fallbackKind, fallbackKey);
    }
  };
}

export function cardIllustrationUrl(imageKey) {
  return `/assets/cards/${imageKey}.png`;
}

export function topicIllustrationUrl(iconKey) {
  // Reuse our rich generated card illustrations for matching topics
  const map = {
    family: "happy_family",
    friends: "friends_cafe",
    appearance: "glasses_book",
    personality: "friends_cafe",
    daily_life: "alarm_clock",
    clothing: "jacket_coat",
    objects: "backpack",
    materials: "wooden_chair",
    food: "apple_coffee",
    cafe_dining: "pizza_pasta",
    travel: "passport_plane",
    transport_city: "bicycle",
    trips_stays: "suitcase_train",
    grammar: "glasses_book",
    tenses_verbs: "alarm_clock",
    modals_clauses: "glass_bottle",
    cyrillic_sounds: "glasses_book",
    noun_gender: "backpack",
    russian_cases: "passport_plane",
    daily_verbs: "alarm_clock",
    food_cafe: "pizza_pasta",
    cafe: "pizza_pasta",
    travel_transport: "bicycle",
    transport: "bicycle",
    hotel: "suitcase_train",
    sparkles: "glass_bottle",
    clock_grammar: "alarm_clock",
    grammar_cyrillic: "glasses_book",
    grammar_gender: "backpack",
    grammar_cases: "passport_plane",
  };
  const mapped = map[iconKey] || iconKey;
  return `/assets/cards/${mapped}.png`;
}

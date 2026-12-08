/**
 * Scrollify Iconography & Asset Resolver
 * - Unified Phosphor Icons SVG library for all functional UI icons (sharp vector at every DPR)
 * - 5 Cartoon Flat-Vector Bottom Tab Bar Icons (untouched, harmonized with Muse capsule)
 * - Original illustrations for oranges, achievements, mascot & topic emblems
 */

export const PHOSPHOR_ICONS = {
  // Phosphor Regular / Bold / Fill 256x256 paths
  speakerHigh: `<svg viewBox="0 0 64 64" fill="none" aria-hidden="true"><path d="M33 12.5C33 9.7 29.7 8.2 27.6 10L17.5 19H11C7.7 19 5 21.7 5 25V39C5 42.3 7.7 45 11 45H17.5L27.6 54C29.7 55.8 33 54.3 33 51.5V12.5Z" fill="currentColor"/><path d="M41.5 23.5C45.4 27.4 45.4 36.6 41.5 40.5" stroke="currentColor" stroke-width="5.5" stroke-linecap="round"/><path d="M49.5 16C57 23.8 57 40.2 49.5 48" stroke="currentColor" stroke-width="5.5" stroke-linecap="round" opacity="0.82"/></svg>`,
  turtle: `<svg viewBox="0 0 64 64" fill="none" aria-hidden="true"><path d="M12 41C12 27.5 21.2 19 32.5 19C43.2 19 50.5 26.8 51.2 38.5C51.3 40.5 49.7 42 47.8 42H15.5C13.5 42 12 42 12 41Z" fill="currentColor"/><path d="M22 25.5C25.5 22.8 30 22 34.5 22.8" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" opacity="0.45"/><path d="M26 21V39M38 22V39M16 32.5H48" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity="0.28"/><path d="M48 34.5C50.5 32.5 53.5 29 56.5 29.5C60.2 30.1 61.5 33.8 60.4 37.2C59.4 40.2 56.2 42 52 42H47.5" fill="currentColor"/><circle cx="55.2" cy="34.2" r="1.8" fill="#FFFFFF"/><path d="M12.5 38.5L7.5 41.5" stroke="currentColor" stroke-width="4.5" stroke-linecap="round"/><rect x="16" y="42" width="8.5" height="9.5" rx="4.2" fill="currentColor"/><rect x="37" y="42" width="8.5" height="9.5" rx="4.2" fill="currentColor"/></svg>`,
  // Tab-Bar-style multi-color cartoon flat-vector Lightbulb & Checkmarks (matching CARTOON_TAB_SVGS!)
  lightbulb: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M16 1.8V4.3M5.8 6.2L7.7 8.1M26.2 6.2L24.3 8.1M2.6 14.2H5.1M26.9 14.2H29.4" stroke="#F79E28" stroke-width="2.4" stroke-linecap="round"/><path d="M16 6.7C10.9 6.7 7.1 10.5 7.1 15.2C7.1 18.3 8.8 20.8 10.9 22.5C11.5 23 11.9 23.7 11.9 24.5V25.1H20.1V24.5C20.1 23.7 20.5 23 21.1 22.5C23.2 20.8 24.9 18.3 24.9 15.2C24.9 10.5 21.1 6.7 16 6.7Z" fill="#E68616"/><path d="M16 5.6C11 5.6 7.3 9.3 7.3 14C7.3 17 9 19.4 11.1 21.1C11.7 21.6 12 22.3 12 23.1V23.7H20V23.1C20 22.3 20.3 21.6 20.9 21.1C23 19.4 24.7 17 24.7 14C24.7 9.3 21 5.6 16 5.6Z" fill="#FFC832"/><path d="M10.6 13.7C10.6 10.8 12.7 8.7 15.5 8.5" stroke="#FFF7CC" stroke-width="2.5" stroke-linecap="round"/><circle cx="11.1" cy="16.9" r="1.25" fill="#FFF7CC"/><path d="M13.4 17L14.9 15L16 16.3L17.1 15L18.6 17M16 16.3V22.4" stroke="#D97214" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" opacity="0.68"/><rect x="11.3" y="23.1" width="9.4" height="3.2" rx="1.6" fill="#7FA6DE"/><rect x="12.1" y="25.9" width="7.8" height="2.6" rx="1.3" fill="#557DB5"/><path d="M13.6 28.5H18.4C18.2 29.9 17.2 30.7 16 30.7C14.8 30.7 13.8 29.9 13.6 28.5Z" fill="#3D5E8F"/></svg>`,
  bookmark: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M184,32H72A16,16,0,0,0,56,48V224a8,8,0,0,0,12.24,6.78L128,193.43l59.77,37.35A8,8,0,0,0,200,224V48A16,16,0,0,0,184,32Zm0,177.57-51.77-32.35a8,8,0,0,0-8.48,0L72,209.57V48H184Z"/></svg>`,
  bookmarkFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M184,32H72A16,16,0,0,0,56,48V224a8,8,0,0,0,12.24,6.78L128,193.43l59.77,37.35A8,8,0,0,0,200,224V48A16,16,0,0,0,184,32Z"/></svg>`,
  checkBold: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><circle cx="15.5" cy="17.2" r="12.2" fill="#218B4E"/><circle cx="15.5" cy="15.4" r="12.2" fill="#36C26F"/><path d="M8.1 11.4C9.7 8.2 12.6 6.3 16.2 6.2" stroke="#A6F5C4" stroke-width="2.2" stroke-linecap="round"/><path d="M10 16.6L13.9 20.4L21.8 12.2" stroke="#1C7842" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" opacity="0.52"/><path d="M10 15.4L13.9 19.2L21.8 11" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="25.6" cy="6.8" r="2.7" fill="#F79E28"/><circle cx="25" cy="6.2" r="0.95" fill="#FFF4B8"/></svg>`,
  checkPuck: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M6.4 18.2L13 24.4L25.6 11.2" stroke="#2D8A00" stroke-width="6.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.46"/><path d="M6.4 16.6L13 22.8L25.6 9.6" stroke="#FFFFFF" stroke-width="5.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M14.2 20.8L24.2 10.4" stroke="#E9FFD8" stroke-width="1.6" stroke-linecap="round" opacity="0.85"/><circle cx="25.8" cy="21.6" r="2.8" fill="#FFD046"/><circle cx="25.1" cy="20.9" r="0.95" fill="#FFFFFF" opacity="0.88"/></svg>`,
  xBold: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M208.49,191.51a12,12,0,0,1-17,17L128,145,64.49,208.49a12,12,0,0,1-17-17L111,128,47.51,64.49a12,12,0,0,1,17-17L128,111l63.51-63.52a12,12,0,0,1,17,17L145,128Z"/></svg>`,
  pawPrintFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M240,108a28,28,0,1,1-28-28A28,28,0,0,1,240,108ZM72,108a28,28,0,1,0-28,28A28,28,0,0,0,72,108ZM92,88A28,28,0,1,0,64,60,28,28,0,0,0,92,88Zm72,0a28,28,0,1,0-28-28A28,28,0,0,0,164,88Zm23.12,60.86a35.3,35.3,0,0,1-16.87-21.14,44,44,0,0,0-84.5,0A35.25,35.25,0,0,1,68.88,148.86,40,40,0,0,0,88,224a39.48,39.48,0,0,0,15.52-3.13,64.09,64.09,0,0,1,48.87,0,40,40,0,0,0,34.73-72Z"/></svg>`,
  arrowLeft: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,128a8,8,0,0,1-8,8H59.31l58.35,58.34a8,8,0,0,1-11.32,11.32l-72-72a8,8,0,0,1,0-11.32l72-72a8,8,0,0,1,11.32,11.32L59.31,120H216A8,8,0,0,1,224,128Z"/></svg>`,
  arrowRight: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M221.66,133.66l-72,72a8,8,0,0,1-11.32-11.32L196.69,136H40a8,8,0,0,1,0-16H196.69L138.34,61.66a8,8,0,0,1,11.32-11.32l72,72A8,8,0,0,1,221.66,133.66Z"/></svg>`,
  caretRight: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M181.66,133.66l-80,80a8,8,0,0,1-11.32-11.32L164.69,128,90.34,53.66a8,8,0,0,1,11.32-11.32l80,80A8,8,0,0,1,181.66,133.66Z"/></svg>`,
  plus: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,128a8,8,0,0,1-8,8H136v80a8,8,0,0,1-16,0V136H40a8,8,0,0,1,0-16h80V40a8,8,0,0,1,16,0v80h80A8,8,0,0,1,224,128Z"/></svg>`,
  minus: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,128a8,8,0,0,1-8,8H40a8,8,0,0,1,0-16H216A8,8,0,0,1,224,128Z"/></svg>`,
  crosshair: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M232,120H215.63A88.14,88.14,0,0,0,136,40.37V24a8,8,0,0,0-16,0V40.37A88.14,88.14,0,0,0,40.37,120H24a8,8,0,0,0,0,16H40.37A88.14,88.14,0,0,0,120,215.63V232a8,8,0,0,0,16,0V215.63A88.14,88.14,0,0,0,215.63,136H232a8,8,0,0,0,0-16Zm-96,79.55V184a8,8,0,0,0-16,0v15.55A72.12,72.12,0,0,1,56.45,136H72a8,8,0,0,0,0-16H56.45A72.12,72.12,0,0,1,120,56.45V72a8,8,0,0,0,16,0V56.45A72.12,72.12,0,0,1,199.55,120H184a8,8,0,0,0,0,16h15.55A72.12,72.12,0,0,1,136,199.55ZM128,96a32,32,0,1,0,32,32A32,32,0,0,0,128,96Zm0,48a16,16,0,1,1,16-16A16,16,0,0,1,128,144Z"/></svg>`,
  lockKeyFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M208,80H176V56a48,48,0,0,0-96,0V80H48A16,16,0,0,0,32,96V208a16,16,0,0,0,16,16H208a16,16,0,0,0,16-16V96A16,16,0,0,0,208,80ZM136,158.63V184a8,8,0,0,1-16,0V158.63a24,24,0,1,1,16,0ZM160,80H96V56a32,32,0,0,1,64,0Z"/></svg>`,
  arrowsClockwise: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M240,56v48a8,8,0,0,1-8,8H184a8,8,0,0,1,0-16H211.4L184.81,71.64A81.59,81.59,0,0,0,128,48a80,80,0,1,0,56.57,136.57,8,8,0,0,1,11.32,11.32A96,96,0,1,1,195.88,60.11L224,85.88V56a8,8,0,0,1,16,0Z"/></svg>`,
  shieldCheckFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M208,40H48A16,16,0,0,0,32,56v58.78c0,89.61,75.82,119.34,91,124.39a15.53,15.53,0,0,0,10,0c15.2-5.05,91-34.78,91-124.39V56A16,16,0,0,0,208,40Zm-34.34,69.66-56,56a8,8,0,0,1-11.32,0l-24-24a8,8,0,0,1,11.32-11.32L112,148.69l50.34-50.35a8,8,0,0,1,11.32,11.32Z"/></svg>`,
  starFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M234.29,114.85l-45,38.83L203,211.75a16.4,16.4,0,0,1-24.5,17.82L128,198.49,77.47,229.57A16.4,16.4,0,0,1,53,211.75l13.76-58.07-45-38.83A16.46,16.46,0,0,1,31.08,86l59-4.76,22.76-55.08a16.36,16.36,0,0,1,30.27,0l22.75,55.08,59,4.76a16.46,16.46,0,0,1,9.37,28.86Z"/></svg>`,
  giftFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M216,72H180.92c.39-.33.79-.65,1.17-1A29.53,29.53,0,0,0,192,49.57,32.62,32.62,0,0,0,158.44,16,29.53,29.53,0,0,0,137,25.91a54.94,54.94,0,0,0-9,14.48,54.94,54.94,0,0,0-9-14.48A29.53,29.53,0,0,0,97.56,16,32.62,32.62,0,0,0,64,49.57,29.53,29.53,0,0,0,73.91,71c.38.33.78.65,1.17,1H40A16,16,0,0,0,24,88v32a16,16,0,0,0,16,16v64a16,16,0,0,0,16,16H200a16,16,0,0,0,16-16V136a16,16,0,0,0,16-16V88A16,16,0,0,0,216,72ZM149,36.51a13.69,13.69,0,0,1,10-4.5h.49A16.62,16.62,0,0,1,176,49.08a13.69,13.69,0,0,1-4.5,10c-9.49,8.4-25.24,11.36-35,12.4C137.7,60.89,141,45.5,149,36.51Zm-64.09.36A16.63,16.63,0,0,1,96.59,32h.49a13.69,13.69,0,0,1,10,4.5c8.39,9.48,11.35,25.2,12.39,34.92-9.72-1-25.44-4-34.92-12.39a13.69,13.69,0,0,1-4.5-10A16.6,16.6,0,0,1,84.87,36.87ZM40,88h80v32H40Zm16,48h64v64H56Zm144,64H136V136h64Zm16-80H136V88h80v32Z"/></svg>`,
  flameFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M173.79,51.48a221.25,221.25,0,0,0-41.67-34.34,8,8,0,0,0-8.24,0A221.25,221.25,0,0,0,82.21,51.48C54.59,80.48,40,112.47,40,144a88,88,0,0,0,176,0C216,112.47,201.41,80.48,173.79,51.48ZM128,208a40,40,0,0,1-40-40c0-18.88,12.83-37.75,27.06-53.7a8,8,0,0,1,11.88,0C141.17,130.25,154,149.12,154,168A40,40,0,0,1,128,208Z"/></svg>`,
  lockSimpleFill: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M208,80H176V56a48,48,0,0,0-96,0V80H48A16,16,0,0,0,32,96V208a16,16,0,0,0,16,16H208a16,16,0,0,0,16-16V96A16,16,0,0,0,208,80ZM96,56a32,32,0,0,1,64,0V80H96Z"/></svg>`,
  bookOpen: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,48H160a40,40,0,0,0-32,16A40,40,0,0,0,96,48H32A16,16,0,0,0,16,64V192a16,16,0,0,0,16,16H96a24,24,0,0,1,24,24,8,8,0,0,0,16,0,24,24,0,0,1,24-24h64a16,16,0,0,0,16-16V64A16,16,0,0,0,224,48ZM96,192H32V64H96a24,24,0,0,1,24,24V200A39.81,39.81,0,0,0,96,192Zm128,0H160a39.81,39.81,0,0,0-24,8V88a24,24,0,0,1,24-24h64Z"/></svg>`,
  chatCircle: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M128,24A104,104,0,0,0,36.18,176.88L24.83,210.93a16,16,0,0,0,20.24,20.24l34.05-11.35A104,104,0,1,0,128,24Zm0,192a87.87,87.87,0,0,1-44.06-11.81,8,8,0,0,0-6.54-.67L40,216,52.47,178.6a8,8,0,0,0-.66-6.54A88,88,0,1,1,128,216Z"/></svg>`,
  sealCheckFill: `<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M11 20.5L8.8 30L16 26.8L23.2 30L21 20.5" fill="#E07B18"/><circle cx="16" cy="15.2" r="11" fill="#D97214"/><circle cx="16" cy="13.6" r="11" fill="#FFC832"/><path d="M9.6 9.6C11.1 7 13.7 5.5 16.6 5.4" stroke="#FFF4B8" stroke-width="2.1" stroke-linecap="round"/><path d="M11 14.1L14.5 17.6L21.3 10.4" stroke="#FFFFFF" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  sparkle: `<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M229.66,114.62l-52.82-19.79L157.05,42a16,16,0,0,0-29.9,0L107.36,94.83,54.54,114.62a16,16,0,0,0,0,30l52.82,19.79,19.79,52.82a16,16,0,0,0,29.9,0l19.79-52.82,52.82-19.79a16,16,0,0,0,0-30Z"/></svg>`,
};

export function phIcon(name, className = "ph-ico") {
  const svg = PHOSPHOR_ICONS[name] || "";
  if (!svg) return "";
  return `<span class="${className}" aria-hidden="true">${svg}</span>`;
}

export function orangeArtHtml(size = 18) {
  return `<img src="./assets/pet/items/orange_currency.png" alt="" class="inline-orange-art" width="${size}" height="${size}" style="width:${size}px;height:${size}px" />`;
}

export const CARD_ACTION_ICONS = {
  audio: PHOSPHOR_ICONS.speakerHigh,
  hint: PHOSPHOR_ICONS.lightbulb,
  save: PHOSPHOR_ICONS.bookmark,
  saveFilled: PHOSPHOR_ICONS.bookmarkFill,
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
    <path d="M7.5 7.5C7.5 5.6 9 4 11 4H21C23 4 24.5 5.6 24.5 7.5V27.6C24.5 28.8 23.1 29.5 22.1 28.8L16 24.2L9.9 28.8C8.9 29.5 7.5 28.8 7.5 27.6V7.5Z" fill="#D97214"/>
    <path d="M7.5 6.2C7.5 4.4 9 3 11 3H21C23 3 24.5 4.4 24.5 6.2V26.2C24.5 27.4 23.1 28.1 22.1 27.4L16 22.8L9.9 27.4C8.9 28.1 7.5 27.4 7.5 26.2V6.2Z" fill="#F79E28"/>
    <rect x="10.2" y="5.8" width="2.8" height="11.5" rx="1.4" fill="#FFD066" opacity="0.78"/>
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
    const pngPath = `./assets/nav/tab_${key}.png?v=2`;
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
      imgEl.src = "./assets/mascot/capybara_master.png";
    } else {
      imgEl.src = buildFallbackSvgUrl(fallbackKind, fallbackKey);
    }
  };
}

export function cardIllustrationUrl(imageKey) {
  return `./assets/cards/${imageKey}.png`;
}

export function topicIllustrationUrl(iconKey) {
  const map = {
    family: "./assets/cards/happy_family.png",
    friends: "./assets/cards/friends_cafe.png",
    appearance: "./assets/avatars/avatar_3.png",
    personality: "./assets/avatars/avatar_8.png",
    daily_life: "./assets/cards/alarm_clock.png",
    clothing: "./assets/cards/sweater_wool.png",
    objects: "./assets/cards/backpack.png",
    materials: "./assets/cards/wooden_chair.png",
    food: "./assets/cards/apple_coffee.png",
    cafe_dining: "./assets/cards/pizza_pasta.png",
    food_cafe: "./assets/cards/pizza_pasta.png",
    cafe: "./assets/cards/pizza_pasta.png",
    travel: "./assets/cards/passport_plane.png",
    transport_city: "./assets/cards/bicycle.png",
    travel_transport: "./assets/cards/bicycle.png",
    transport: "./assets/cards/bicycle.png",
    trips_stays: "./assets/cards/suitcase_train.png",
    hotel: "./assets/cards/suitcase_train.png",
    grammar: "./assets/cards/glasses_book.png",
    tenses_verbs: "./assets/achievements/checkpoint.png",
    daily_verbs: "./assets/achievements/checkpoint.png",
    clock_grammar: "./assets/achievements/checkpoint.png",
    modals_clauses: "./assets/achievements/flawless.png",
    sparkles: "./assets/achievements/flawless.png",
    cyrillic_sounds: "./assets/achievements/bookworm.png",
    grammar_cyrillic: "./assets/achievements/bookworm.png",
    cyrillic: "./assets/achievements/bookworm.png",
    noun_gender: "./assets/achievements/word_expert.png",
    grammar_gender: "./assets/achievements/word_expert.png",
    gender: "./assets/achievements/word_expert.png",
    russian_cases: "./assets/achievements/language_master.png",
    grammar_cases: "./assets/achievements/language_master.png",
    cases: "./assets/achievements/language_master.png",
  };
  return map[iconKey] || "./assets/cards/glasses_book.png";
}

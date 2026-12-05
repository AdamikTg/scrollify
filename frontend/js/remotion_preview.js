const img = document.getElementById("webp-demo");
let cachedUrl = null;
fetch("/assets/pet/anim/capy_wave_stage12.webp")
  .then((r) => (r.ok ? r.blob() : null))
  .then((b) => {
    if (b) cachedUrl = URL.createObjectURL(b);
  })
  .catch(() => {});

img?.addEventListener("click", () => {
  if (!cachedUrl) return;
  const prev = cachedUrl;
  fetch("/assets/pet/anim/capy_wave_stage12.webp")
    .then((r) => r.blob())
    .then((b) => {
      cachedUrl = URL.createObjectURL(b);
      img.src = cachedUrl;
      URL.revokeObjectURL(prev);
    })
    .catch(() => {});
});

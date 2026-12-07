import { api, haptic } from "../api.js?v=1796662179";
import { attachSafeImgFallback, topicIllustrationUrl } from "../icons.js?v=1796662179";
import { escapeHtml } from "../vfx.js?v=1796662179";

/**
 * Saved Materials Tab:
 * - Groups saved cards into circular topic elements with saved count badge
 * - Tapping a circle opens a dedicated vertical saved feed for that topic
 * - Clean empty state with Capybara when nothing is saved yet
 */
export async function renderSavedScreen({ container, t, signal = undefined, isStale = null, onOpenSavedGroup, onGoFeed }) {
  const data = await api.getSaved({ signal });
  if (isStale?.()) return () => {};
  const groups = data.groups || [];
  const limits = data.limits || {};

  if (!groups.length) {
    container.innerHTML = `
      <div class="scroll-screen">
        <div class="screen-header">
          <h1 class="screen-title">${t("saved_title")}</h1>
        </div>
        <div class="empty-state-box">
          <img src="./assets/mascot/capybara_master.png" alt="Capybara" data-safe-mascot />
          <h2 style="font-size:20px">${t("saved_empty_title")}</h2>
          <p class="flow-sub" style="max-width:300px">${t("saved_empty_desc")}</p>
          <button type="button" class="btn btn-primary" data-go-feed>${t("saved_go_feed")}</button>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    container.querySelector("[data-go-feed]")?.addEventListener("click", () => {
      haptic("light");
      onGoFeed?.();
    });
    return () => {};
  }

  const limitBadge = limits.is_premium
    ? `${limits.saved_total} ∞`
    : `${limits.saved_total} / ${limits.save_limit || 20}`;

  container.innerHTML = `
    <div class="scroll-screen">
      <div class="screen-header">
        <h1 class="screen-title">${t("saved_title")}</h1>
        <span class="profile-id-pill tabular">${limitBadge}</span>
      </div>
      <div class="saved-circles-grid">
        ${groups
          .map(
            (g) => `
          <button type="button" class="saved-topic-bubble" data-saved-topic="${g.topic_id}">
            <span class="saved-topic-circle">
              <img src="${topicIllustrationUrl(g.icon_key)}" alt="" data-topic-img="${g.icon_key}" />
              <span class="saved-count-badge tabular">${g.count}</span>
            </span>
            <span style="font-size:14.5px;font-weight:500">${escapeHtml(g.title)}</span>
            <span style="font-size:12px;color:var(--text-secondary)">${g.count} ${t("saved_items_label")}</span>
          </button>`
          )
          .join("")}
      </div>
    </div>
  `;

  container.querySelectorAll("[data-topic-img]").forEach((img) => {
    attachSafeImgFallback(img, "topic", img.dataset.topicImg);
  });

  container.querySelectorAll("[data-saved-topic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      haptic("selection");
      const grp = groups.find((x) => x.topic_id === btn.dataset.savedTopic);
      if (grp) onOpenSavedGroup?.(grp);
    });
  });

  return () => {};
}

import { api, haptic, openTelegramInvoice } from "../api.js?v=1796739269";
import { playTapPop, speakText } from "../audio.js?v=1796739269";
import { attachSafeImgFallback, phIcon } from "../icons.js?v=1796739269";
import { createTranslator } from "../i18n.js?v=1796739269";
import { escapeHtml, showToast } from "../vfx.js?v=1796739269";

/**
 * Fullscreen Flows:
 * 1) Multi-step Onboarding Survey (Language -> Age Category -> 4 Levels)
 * 2) Adaptive 10-question Diagnostic + Skip + Results Dashboard (Skills Chart + Route)
 * 3) Scrollify Premium Paywall (50 Stars / 30 days)
 * 4) Daily Mood Check-in (5 Capybara emotions + Skip)
 */

export function runOnboardingFlow({ state, onComplete }) {
  const root = document.getElementById("flow-root");
  root.classList.remove("hidden");

  let step = 0;
  let lang = state.bootstrap?.user?.ui_language || "ru";
  let ageGroup = "18_24";
  let level = 1;

  function render() {
    const t = createTranslator(lang);
    const pct = ((step + 1) / 3) * 100;
    const moodPose = step === 0 ? "./assets/mascot/capybara_master.png" : step === 1 ? "./assets/moods/good.png" : "./assets/moods/ideal.png";

    let bodyHtml = "";
    if (step === 0) {
      bodyHtml = `
        <div class="duo-onb-hero">
          <img class="duo-onb-mascot" src="${moodPose}" alt="Capybara" data-safe-mascot />
          <div class="duo-onb-bubble">${t("onb_lang_speech")}</div>
        </div>
        <h1 class="flow-heading">${t("onb_lang_title")}</h1>
        <div class="option-stack">
          <button type="button" class="choice-card duo-choice-card ${lang === "ru" ? "is-selected" : ""}" data-pick-lang="ru">
            <span class="duo-badge-orb is-sky">RU</span>
            <div style="flex:1;min-width:0">
              <div class="choice-title">${t("onb_lang_ru")}</div>
              <div class="choice-desc">${t("onb_lang_ru_desc")}</div>
            </div>
            <span class="choice-radio"></span>
          </button>
          <button type="button" class="choice-card duo-choice-card ${lang === "en" ? "is-selected" : ""}" data-pick-lang="en">
            <span class="duo-badge-orb is-emerald">EN</span>
            <div style="flex:1;min-width:0">
              <div class="choice-title">${t("onb_lang_en")}</div>
              <div class="choice-desc">${t("onb_lang_en_desc")}</div>
            </div>
            <span class="choice-radio"></span>
          </button>
        </div>
      `;
    } else if (step === 1) {
      const ages = [
        { id: "under_14", tone: "is-emerald", ic: "sparkle" },
        { id: "14_17", tone: "is-sky", ic: "starFill" },
        { id: "18_24", tone: "is-violet", ic: "flameFill" },
        { id: "25_34", tone: "is-amber", ic: "lightbulb" },
        { id: "35_44", tone: "is-coral", ic: "bookOpen" },
        { id: "45_plus", tone: "is-sky", ic: "sealCheckFill" },
      ];
      bodyHtml = `
        <div class="duo-onb-hero">
          <img class="duo-onb-mascot" src="${moodPose}" alt="Capybara" data-safe-mascot />
          <div class="duo-onb-bubble">${t("onb_age_speech")}</div>
        </div>
        <h1 class="flow-heading">${t("onb_age_title")}</h1>
        <div class="option-grid-2">
          ${ages
            .map(
              (a) => `
            <button type="button" class="choice-card duo-choice-card is-compact ${ageGroup === a.id ? "is-selected" : ""}" data-pick-age="${a.id}">
              <span class="duo-badge-orb is-sm ${a.tone}">${phIcon(a.ic)}</span>
              <div class="choice-title" style="flex:1">${t("age_" + a.id)}</div>
            </button>`
            )
            .join("")}
        </div>
      `;
    } else {
      const levels = [
        { lv: 1, tag: "A0", tone: "is-emerald" },
        { lv: 2, tag: "A1", tone: "is-sky" },
        { lv: 3, tag: "A2", tone: "is-amber" },
        { lv: 4, tag: "B1+", tone: "is-violet" },
      ];
      bodyHtml = `
        <div class="duo-onb-hero">
          <img class="duo-onb-mascot" src="${moodPose}" alt="Capybara" data-safe-mascot />
          <div class="duo-onb-bubble">${t("onb_lvl_speech")}</div>
        </div>
        <h1 class="flow-heading">${t("onb_lvl_title")}</h1>
        <div class="option-stack">
          ${levels
            .map(
              ({ lv, tag, tone }) => `
            <button type="button" class="choice-card duo-choice-card ${level === lv ? "is-selected" : ""}" data-pick-lvl="${lv}">
              <span class="duo-badge-orb ${tone}">${tag}</span>
              <div style="flex:1;min-width:0">
                <div class="choice-title">${t("lvl_" + lv)}</div>
                <div class="choice-desc">${t("lvl_" + lv + "_desc")}</div>
              </div>
              <span class="choice-radio"></span>
            </button>`
            )
            .join("")}
        </div>
      `;
    }

    root.innerHTML = `
      <div class="flow-frame duo-flow-frame">
        <div class="flow-topbar">
          ${step > 0 ? `<button type="button" class="btn-ghost" data-back>← ${t("btn_back")}</button>` : ""}
          <div class="flow-progress-track duo-candy-track"><div class="flow-progress-fill duo-candy-fill" style="width:${pct}%"></div></div>
        </div>
        ${bodyHtml}
        <div class="flow-footer">
          <button type="button" class="btn btn-primary btn-full duo-cta-green" data-next>${t("btn_continue")}</button>
        </div>
      </div>
    `;

    root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    root.querySelectorAll("[data-pick-lang]").forEach((btn) =>
      btn.addEventListener("click", () => {
        haptic("selection");
        playTapPop();
        lang = btn.dataset.pickLang;
        render();
      })
    );
    root.querySelectorAll("[data-pick-age]").forEach((btn) =>
      btn.addEventListener("click", () => {
        haptic("selection");
        playTapPop();
        ageGroup = btn.dataset.pickAge;
        // Update selection in-place without rebuilding DOM or replaying entrance animation!
        root.querySelectorAll("[data-pick-age]").forEach((b) =>
          b.classList.toggle("is-selected", b.dataset.pickAge === ageGroup)
        );
      })
    );
    root.querySelectorAll("[data-pick-lvl]").forEach((btn) =>
      btn.addEventListener("click", () => {
        haptic("selection");
        playTapPop();
        level = Number(btn.dataset.pickLvl);
        root.querySelectorAll("[data-pick-lvl]").forEach((b) =>
          b.classList.toggle("is-selected", Number(b.dataset.pickLvl) === level)
        );
      })
    );
    root.querySelector("[data-back]")?.addEventListener("click", () => {
      step = Math.max(0, step - 1);
      render();
    });
    root.querySelector("[data-next]")?.addEventListener("click", async () => {
      haptic("light");
      if (step < 2) {
        step += 1;
        render();
      } else {
        const updated = await api.submitOnboarding({
          ui_language: lang,
          age_group: ageGroup,
          declared_level: level,
        });
        onComplete(updated);
      }
    });
  }

  render();
}

export function runDiagnosticFlow({ state, onFinish }) {
  const root = document.getElementById("flow-root");
  root.classList.remove("hidden");
  const t = createTranslator(state.bootstrap.user.ui_language);
  const targetLang = state.bootstrap.user.direction === "ru_en" ? "en" : "ru";

  const answered = [];

  function renderOffer() {
    const isRu = state.bootstrap.user.ui_language === "ru";
    root.innerHTML = `
      <div class="flow-frame duo-flow-frame">
        <div class="flow-topbar">
          <div class="flow-progress-track duo-candy-track"><div class="flow-progress-fill duo-candy-fill" style="width:92%"></div></div>
        </div>
        <div class="duo-onb-hero">
          <img class="duo-onb-mascot" src="./assets/moods/good.png" alt="Capybara" data-safe-mascot />
          <div class="duo-onb-bubble">${isRu ? "С чего начнём обучение?" : "Where should we start?"}</div>
        </div>
        <h1 class="flow-heading">${t("diag_offer_title")}</h1>
        <div class="option-stack">
          <button type="button" class="choice-card duo-choice-card is-recommended-card" data-start-diag>
            <span class="duo-rec-pill">${isRu ? "РЕКОМЕНДУЕМ" : "RECOMMENDED"}</span>
            <span class="duo-badge-orb is-sky">${phIcon("sparkle")}</span>
            <div style="flex:1;min-width:0">
              <div class="choice-title">${t("diag_start")}</div>
              <div class="choice-desc">${t("diag_offer_desc")}</div>
            </div>
          </button>
          <button type="button" class="choice-card duo-choice-card" data-skip-diag>
            <span class="duo-badge-orb is-amber">${phIcon("bookOpen")}</span>
            <div style="flex:1;min-width:0">
              <div class="choice-title">${t("diag_skip")}</div>
              <div class="choice-desc">${isRu ? "Начни сразу с первых базовых слов и уроков" : "Jump right into the first beginner words & lessons"}</div>
            </div>
          </button>
        </div>
      </div>
    `;
    root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    root.querySelector("[data-start-diag]")?.addEventListener("click", () => {
      playTapPop();
      loadNextQuestion();
    });
    root.querySelector("[data-skip-diag]")?.addEventListener("click", async () => {
      playTapPop();
      await api.diagSkip();
      onFinish({ skipped: true });
    });
  }

  async function loadNextQuestion() {
    const res = await api.diagNext(answered);
    if (res.done || !res.question) {
      const result = await api.diagComplete(answered);
      renderResults(result);
      return;
    }

    const q = res.question;
    let picked = null;
    const pct = Math.round((res.index / res.total) * 100);

    function drawQ() {
      root.innerHTML = `
        <div class="flow-frame">
          <div class="flow-topbar">
            <span class="tabular" style="font-size:13px;color:var(--text-secondary)">${res.index}/${res.total}</span>
            <div class="flow-progress-track"><div class="flow-progress-fill" style="width:${pct}%"></div></div>
            <button type="button" class="btn-ghost" data-skip-diag>${t("btn_skip")}</button>
          </div>
          <div class="task-kicker">${t("skill_" + q.skill)}</div>
          <h2 class="task-question">${escapeHtml(q.question)}</h2>
          ${
            q.is_listening && q.tts_text
              ? `<div class="duo-listen-row">
                   <button type="button" class="duo-listen-btn is-normal" data-play-tts aria-label="${t("diag_listen_btn")}">${phIcon("speakerHigh")}</button>
                   <button type="button" class="duo-listen-btn is-slow" data-play-tts-slow aria-label="0.7x">${phIcon("turtle")}</button>
                 </div>`
              : q.prompt
                ? `<div class="surface-card" style="padding:14px 16px;margin-bottom:14px;font-size:17px">${escapeHtml(q.prompt)}</div>`
                : ""
          }
          <div class="option-stack">
            ${q.options
              .map(
                (opt, idx) => `
              <button type="button" class="choice-card ${picked === idx ? "is-selected" : ""}" data-opt="${idx}">
                <div class="choice-title">${escapeHtml(opt)}</div>
                <span class="choice-radio"></span>
              </button>`
              )
              .join("")}
          </div>
          <div class="flow-footer">
            <button type="button" class="btn btn-primary btn-full" data-submit-q ${picked === null ? "disabled" : ""}>${t("btn_continue")}</button>
          </div>
        </div>
      `;

      root.querySelector("[data-play-tts]")?.addEventListener("click", (e) => {
        speakText(q.tts_text, targetLang, e.currentTarget, { rate: 1.0 });
      });
      root.querySelector("[data-play-tts-slow]")?.addEventListener("click", (e) => {
        speakText(q.tts_text, targetLang, e.currentTarget, { rate: 0.68 });
      });
      root.querySelector("[data-skip-diag]")?.addEventListener("click", async () => {
        await api.diagSkip();
        onFinish({ skipped: true });
      });
      root.querySelectorAll("[data-opt]").forEach((btn) =>
        btn.addEventListener("click", () => {
          haptic("selection");
          picked = Number(btn.dataset.opt);
          // Smooth in-place selection update (zero screen bounce!)
          root.querySelectorAll("[data-opt]").forEach((b) =>
            b.classList.toggle("is-selected", Number(b.dataset.opt) === picked)
          );
          const submitBtn = root.querySelector("[data-submit-q]");
          if (submitBtn) submitBtn.disabled = false;
        })
      );
      root.querySelector("[data-submit-q]")?.addEventListener("click", () => {
        if (picked === null) return;
        haptic("light");
        answered.push({ question_id: q.id, selected_index: picked });
        loadNextQuestion();
      });
    }

    drawQ();
    if (q.is_listening && q.tts_text) {
      setTimeout(() => speakText(q.tts_text, targetLang), 200);
    }
  }

  function renderResults(res) {
    const skills = res.skills || {};
    const skillKeys = ["vocabulary", "grammar", "reading", "listening"];
    root.innerHTML = `
      <div class="flow-frame">
        <div class="flow-mascot-box" style="margin-bottom:12px">
          <img class="flow-mascot-img" src="./assets/moods/ideal.png" alt="Capybara" data-safe-mascot />
        </div>
        <h1 class="flow-heading" style="text-align:center">${t("diag_result_title")}</h1>
        <div class="diag-level-card">
          <div class="diag-cefr-pill">${escapeHtml(res.cefr_label)} · ${res.correct_count}/${res.total_questions}</div>
          <div style="font-family:var(--font-display);font-size:24px">${escapeHtml(res.level_label)}</div>
          <div style="font-size:12.5px;color:var(--text-secondary);margin-top:8px">${escapeHtml(res.preliminary_note)}</div>
        </div>

        <div class="surface-card" style="padding:16px;margin-bottom:12px">
          <div style="font-weight:500;margin-bottom:8px">${t("diag_skills_title")}</div>
          <div class="skill-bars">
            ${skillKeys
              .map((sk) => {
                const val = Number(skills[sk] ?? 50);
                return `
                <div class="skill-bar-row">
                  <div class="skill-bar-meta">
                    <span>${t("skill_" + sk)}</span>
                    <span class="tabular" style="font-weight:600">${val}%</span>
                  </div>
                  <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${val}%"></div></div>
                </div>`;
              })
              .join("")}
          </div>
        </div>

        <div class="surface-card" style="padding:16px;margin-bottom:12px">
          <div style="font-weight:500;margin-bottom:6px">${t("diag_strengths")}</div>
          <div style="font-size:14px;color:var(--text-secondary);margin-bottom:12px">${(res.strengths || []).map(escapeHtml).join(" · ")}</div>
          <div style="font-weight:500;margin-bottom:8px">${t("diag_route")}</div>
          <div style="display:flex;flex-direction:column;gap:8px">
            ${(res.route || [])
              .map(
                (r) => `
              <div style="display:flex;gap:10px;align-items:flex-start;font-size:13.5px">
                <span style="width:22px;height:22px;border-radius:50%;background:var(--brand-tint-12);color:var(--brand-primary);display:flex;align-items:center;justify-content:center;font-weight:600;flex-shrink:0">${r.step}</span>
                <div><strong>${escapeHtml(r.title)}</strong><div style="color:var(--text-secondary);font-size:12.5px">${escapeHtml(r.focus)}</div></div>
              </div>`
              )
              .join("")}
          </div>
        </div>

        <div class="flow-footer">
          <button type="button" class="btn btn-primary btn-full" data-done-diag>${t("btn_continue")}</button>
        </div>
      </div>
    `;
    root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));
    root.querySelector("[data-done-diag]")?.addEventListener("click", () => onFinish(res));
  }

  renderOffer();
}

export function runPaywallFlow({ state, onClose }) {
  const root = document.getElementById("flow-root");
  root.classList.remove("hidden");
  const t = createTranslator(state.bootstrap.user.ui_language);

  root.innerHTML = `
    <div class="flow-frame">
      <div class="flow-mascot-box" style="margin-top:6px;margin-bottom:14px">
        <img class="flow-mascot-img is-large" src="./assets/mascot/capybara_paywall.png" alt="Capybara inviting" data-safe-mascot />
      </div>
      <h1 class="flow-heading" style="text-align:center">${t("pw_title")}</h1>
      <p class="flow-sub" style="text-align:center">${t("pw_sub")}</p>

      <div class="paywall-benefits">
        ${["pw_b1", "pw_b2", "pw_b3", "pw_b4", "pw_b5"]
          .map(
            (k) => `
          <div class="paywall-benefit-row">
            <span class="paywall-check">${phIcon("checkBold")}</span>
            <span>${t(k)}</span>
          </div>`
          )
          .join("")}
      </div>

      <div style="text-align:center;font-size:12px;color:var(--text-secondary);margin-bottom:8px">${t("pw_terms")}</div>

      <div class="flow-footer">
        <button type="button" class="btn btn-primary btn-full" data-buy-stars>⭐ ${t("pw_buy")}</button>
        <button type="button" class="btn btn-secondary btn-full" data-continue-free>${t("pw_free")}</button>
      </div>
    </div>
  `;

  root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

  root.querySelector("[data-buy-stars]")?.addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    btn.disabled = true;
    haptic("medium");
    try {
      const inRealTelegram = Boolean(window.Telegram?.WebApp?.initData);
      const inv = await api.createStarsInvoice();
      if (inRealTelegram && inv.mode === "telegram_stars" && inv.invoice_link) {
        openTelegramInvoice(inv.invoice_link, async (status) => {
          if (status === "paid") {
            await api.markPaywallSeen();
            onClose({ purchased: true });
          } else {
            btn.disabled = false;
          }
        });
      } else if (inv.mode === "sandbox" || (!inRealTelegram && state.bootstrap.allow_test_stars_purchase)) {
        // Safe local loopback sandbox purchase when previewing outside Telegram
        await api.sandboxSubscription("activate");
        showToast({
          title: "Scrollify Premium (Sandbox)",
          subtitle: t("pw_terms"),
          duration: 1800,
        });
        onClose({ purchased: true });
      } else {
        showToast({ title: "Telegram Stars", subtitle: "Configure BOT_TOKEN in .env for live Stars payments." });
        btn.disabled = false;
      }
    } catch (err) {
      showToast({ title: "Error", subtitle: err.message });
      btn.disabled = false;
    }
  });

  root.querySelector("[data-continue-free]")?.addEventListener("click", async () => {
    haptic("light");
    await api.markPaywallSeen().catch(() => {});
    onClose({ purchased: false });
  });
}

export function runMoodCheckinFlow({ state, onDone }) {
  const root = document.getElementById("flow-root");
  root.classList.remove("hidden");
  const t = createTranslator(state.bootstrap.user.ui_language);

  const moods = [
    { id: "ideal", img: "./assets/moods/ideal.png" },
    { id: "good", img: "./assets/moods/good.png" },
    { id: "tired", img: "./assets/moods/tired.png" },
    { id: "angry", img: "./assets/moods/angry.png" },
    { id: "bad", img: "./assets/moods/bad.png" },
  ];

  root.innerHTML = `
    <div class="flow-frame">
      <div class="flow-topbar" style="justify-content:flex-end">
        <button type="button" class="btn-ghost" data-skip-mood>${t("mood_skip")}</button>
      </div>
      <h1 class="flow-heading" style="text-align:center">${t("mood_title")}</h1>
      <p class="flow-sub" style="text-align:center">${t("mood_sub")}</p>
      <div class="mood-grid">
        ${moods
          .map(
            (m) => `
          <button type="button" class="mood-card" data-mood="${m.id}">
            <img src="${m.img}" alt="${t("mood_" + m.id)}" data-safe-mascot />
            <span class="mood-card-label">${t("mood_" + m.id)}</span>
          </button>`
          )
          .join("")}
      </div>
    </div>
  `;

  root.querySelectorAll("[data-safe-mascot]").forEach((el) => attachSafeImgFallback(el, "mascot"));

  root.querySelectorAll("[data-mood]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      haptic("selection");
      const res = await api.submitMood(btn.dataset.mood);
      root.classList.add("hidden");
      onDone(res);
    })
  );

  root.querySelector("[data-skip-mood]")?.addEventListener("click", async () => {
    await api.submitMood("skipped");
    root.classList.add("hidden");
    onDone({ mood: "skipped", easing_active: false });
  });
}

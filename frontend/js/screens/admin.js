import { api, haptic } from "../api.js";
import { attachSafeImgFallback } from "../icons.js";
import { escapeHtml, showToast } from "../vfx.js";

function fmtDate(iso) {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleDateString("ru-RU", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
    });
  } catch {
    return iso.slice(0, 10);
  }
}

function fmtDateTime(iso) {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleString("ru-RU", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso.slice(0, 16);
  }
}

function renderMiniBarChartSvg(series, valueKey, color, labelFormatter) {
  const rows = (series || []).slice(-14);
  if (!rows.length) {
    return `<div class="adm-empty-chart">Нет данных за период</div>`;
  }
  const W = 320;
  const H = 112;
  const padL = 8;
  const padR = 8;
  const padT = 14;
  const padB = 22;
  const innerW = W - padL - padR;
  const innerH = H - padT - padB;
  const maxVal = Math.max(1, ...rows.map((r) => Number(r[valueKey] || 0)));
  const step = innerW / rows.length;
  const barW = Math.max(6, Math.min(18, step * 0.62));

  const bars = rows
    .map((r, idx) => {
      const val = Number(r[valueKey] || 0);
      const bh = val > 0 ? Math.max(4, (val / maxVal) * innerH) : 2;
      const x = padL + idx * step + (step - barW) / 2;
      const y = padT + innerH - bh;
      const showLbl = idx === 0 || idx === rows.length - 1 || idx === Math.floor(rows.length / 2);
      const lbl = r.date ? r.date.slice(5) : "";
      return `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="3.5" fill="${val > 0 ? color : "var(--border-hairline)"}" opacity="${val > 0 ? "0.92" : "0.7"}" />
        ${
          val > 0
            ? `<title>${escapeHtml(r.date)}: ${labelFormatter ? labelFormatter(val) : val}</title>`
            : ""
        }
        ${
          showLbl
            ? `<text x="${(x + barW / 2).toFixed(1)}" y="${H - 5}" text-anchor="middle" font-size="9.5" fill="var(--text-tertiary)">${escapeHtml(lbl)}</text>`
            : ""
        }`;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${W} ${H}" class="adm-chart-svg" xmlns="http://www.w3.org/2000/svg">
      <line x1="${padL}" y1="${padT + innerH}" x2="${W - padR}" y2="${padT + innerH}" stroke="var(--border-hairline)" stroke-width="1" />
      ${bars}
    </svg>`;
}

function renderDonutSvg(items, colors) {
  const total = items.reduce((s, it) => s + Number(it.count || 0), 0);
  if (!total) {
    return `<div class="adm-empty-chart">Нет данных</div>`;
  }
  const size = 96;
  const cx = 48;
  const cy = 48;
  const r = 34;
  const circ = 2 * Math.PI * r;
  let offset = 0;

  const segs = items
    .map((it, idx) => {
      const val = Number(it.count || 0);
      if (!val) return "";
      const dash = (val / total) * circ;
      const gap = circ - dash;
      const el = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${colors[idx % colors.length]}" stroke-width="14" stroke-dasharray="${dash.toFixed(2)} ${gap.toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 ${cx} ${cy})" />`;
      offset += dash;
      return el;
    })
    .join("");

  return `
    <div class="adm-donut-row">
      <svg viewBox="0 0 ${size} ${size}" width="92" height="92" style="flex-shrink:0">
        <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="var(--bg-canvas)" stroke-width="14" />
        ${segs}
        <text x="${cx}" y="${cy + 4}" text-anchor="middle" font-size="14" font-weight="600" fill="var(--text-primary)">${total}</text>
      </svg>
      <div class="adm-legend">
        ${items
          .map(
            (it, idx) => `
          <div class="adm-legend-item">
            <span class="adm-legend-dot" style="background:${colors[idx % colors.length]}"></span>
            <span class="adm-legend-name">${escapeHtml(it.label)}</span>
            <strong class="tabular">${it.count}</strong>
          </div>`
          )
          .join("")}
      </div>
    </div>`;
}

/**
 * Full-screen Admin Panel Overlay (opened from Profile exclusively when server confirms is_admin=true).
 */
export function openAdminPanel({ onClose }) {
  const flowRoot = document.getElementById("flow-root");
  if (!flowRoot) return;

  let activeSection = "stats"; // stats | users | gifts
  let activePeriod = "7d"; // today | 7d | 30d | all
  let searchQuery = "";
  let selectedUserId = null;
  let searchDebounce = null;

  flowRoot.classList.remove("hidden", "is-closing");

  function closePanel() {
    haptic("light");
    flowRoot.classList.add("is-closing");
    setTimeout(() => {
      flowRoot.classList.add("hidden");
      flowRoot.classList.remove("is-closing");
      flowRoot.innerHTML = "";
      onClose?.();
    }, 180);
  }

  function renderShell(bodyHtml) {
    flowRoot.innerHTML = `
      <div class="flow-frame adm-frame">
        <div class="adm-topbar">
          <button type="button" class="btn-ghost" data-adm-close>← Назад</button>
          <div class="adm-title-pill">Админ-панель</div>
          <button type="button" class="btn-ghost" data-adm-refresh aria-label="Обновить">↻</button>
        </div>

        <div class="seg-control adm-nav-segs" role="tablist">
          <button type="button" class="seg-btn ${activeSection === "stats" ? "is-active" : ""}" data-adm-tab="stats">Аналитика</button>
          <button type="button" class="seg-btn ${activeSection === "users" ? "is-active" : ""}" data-adm-tab="users">Пользователи</button>
          <button type="button" class="seg-btn ${activeSection === "gifts" ? "is-active" : ""}" data-adm-tab="gifts">Подарки</button>
        </div>

        <div id="adm-body" class="adm-body">${bodyHtml}</div>
      </div>
    `;

    flowRoot.querySelector("[data-adm-close]")?.addEventListener("click", closePanel);
    flowRoot.querySelector("[data-adm-refresh]")?.addEventListener("click", () => {
      haptic("light");
      loadCurrentSection();
    });
    flowRoot.querySelectorAll("[data-adm-tab]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const next = btn.dataset.admTab;
        if (next === activeSection && !selectedUserId) return;
        haptic("selection");
        activeSection = next;
        selectedUserId = null;
        loadCurrentSection();
      })
    );
  }

  async function loadStats() {
    renderShell(`<div class="adm-loading">Загружаем аналитику из базы данных...</div>`);
    try {
      const s = await api.adminStats(activePeriod);
      const u = s.users || {};
      const sub = s.subscriptions || {};
      const rev = s.revenue || {};
      const lr = s.learning || {};
      const ret = s.retention || {};
      const topics = s.popular_topics || [];
      const maxTopicCnt = Math.max(1, ...topics.map((x) => x.interactions || 0));

      const bodyHtml = `
        <div class="adm-period-row">
          ${[
            ["today", "Сегодня"],
            ["7d", "7 дней"],
            ["30d", "30 дней"],
            ["all", "Всё время"],
          ]
            .map(
              ([k, lbl]) => `
            <button type="button" class="adm-period-chip ${activePeriod === k ? "is-active" : ""}" data-adm-period="${k}">${lbl}</button>`
            )
            .join("")}
        </div>

        <!-- Primary KPI Cards -->
        <div class="adm-kpi-grid">
          <div class="adm-kpi-card is-accent">
            <div class="adm-kpi-label">Всего пользователей</div>
            <div class="adm-kpi-val tabular">${u.total ?? 0}</div>
            <div class="adm-kpi-sub">+${u.new ?? 0} за период</div>
          </div>
          <div class="adm-kpi-card">
            <div class="adm-kpi-label">Доход Telegram Stars</div>
            <div class="adm-kpi-val tabular">${rev.stars_period ?? 0} ⭐</div>
            <div class="adm-kpi-sub">Всего: ${rev.stars_all_time ?? 0} ⭐ (без подарков)</div>
          </div>
          <div class="adm-kpi-card">
            <div class="adm-kpi-label">Активные (DAU / WAU / MAU)</div>
            <div class="adm-kpi-val tabular" style="font-size:18px">${u.dau ?? 0} / ${u.wau ?? 0} / ${u.mau ?? 0}</div>
            <div class="adm-kpi-sub">Бесплатных сейчас: ${u.free ?? 0}</div>
          </div>
          <div class="adm-kpi-card">
            <div class="adm-kpi-label">Конверсия Free → Paid</div>
            <div class="adm-kpi-val tabular">${sub.conversion_pct ?? 0}%</div>
            <div class="adm-kpi-sub">${sub.conversion_payers ?? 0} из ${sub.conversion_base ?? 0} платящих</div>
          </div>
        </div>

        <!-- Subscriptions Breakdown -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Подписки и покупки</div>
          <div class="adm-mini-grid">
            <div class="adm-mini-item"><span>Активных</span><strong class="tabular">${sub.active ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Завершившихся</span><strong class="tabular">${sub.expired ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Подаренных активных</span><strong class="tabular">${sub.active_gifted ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Подарено (период / всего)</span><strong class="tabular">${sub.gifted_period ?? 0} / ${sub.gifted_total ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Покупок (период / всего)</span><strong class="tabular">${sub.purchases_period ?? 0} / ${sub.purchases_total ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Sandbox тестов</span><strong class="tabular">${sub.sandbox_purchases_period ?? 0}</strong></div>
          </div>
        </div>

        <!-- Daily Activity & Registrations Charts -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Активные пользователи по дням</div>
          ${renderMiniBarChartSvg(s.series, "active_users", "var(--brand-primary)", (v) => `${v} акт.`)}
        </div>

        <div class="adm-panel-card">
          <div class="adm-card-title">Новые регистрации по дням</div>
          ${renderMiniBarChartSvg(s.series, "new_users", "#FF9F43", (v) => `+${v} рег.`)}
        </div>

        <!-- Learning Engagement -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Учебная активность</div>
          <div class="adm-mini-grid">
            <div class="adm-mini-item"><span>Ср. пролистываний</span><strong class="tabular">${lr.avg_swipes_per_user ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Ср. заданий</span><strong class="tabular">${lr.avg_tasks_per_user ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Точность ответов</span><strong class="tabular" style="color:var(--success)">${lr.accuracy_pct ?? 0}%</strong></div>
            <div class="adm-mini-item"><span>Верно / Ошибок</span><strong class="tabular">${lr.correct ?? 0} / ${lr.wrong ?? 0}</strong></div>
          </div>
        </div>

        <!-- Retention D1 / D7 / D30 -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Удержание (Retention Cohort)</div>
          <div class="adm-ret-row">
            ${[
              ["День 1 (D1)", ret.d1],
              ["День 7 (D7)", ret.d7],
              ["День 30 (D30)", ret.d30],
            ]
              .map(([lbl, r]) => {
                const rate = r?.rate ?? 0;
                const el = r?.eligible ?? 0;
                const hit = r?.retained ?? 0;
                return `
                  <div class="adm-ret-tile">
                    <div class="adm-ret-pct tabular">${rate}%</div>
                    <div class="adm-ret-lbl">${lbl}</div>
                    <div class="adm-ret-sub tabular">${hit}/${el}</div>
                  </div>`;
              })
              .join("")}
          </div>
        </div>

        <!-- Languages & Levels Distributions -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Распределение по языкам</div>
          ${renderDonutSvg(s.languages || [], ["#557DB5", "#FF9F43"])}
        </div>

        <div class="adm-panel-card">
          <div class="adm-card-title">Уровни знаний пользователей</div>
          ${renderDonutSvg(s.levels || [], ["#6CA882", "#557DB5", "#FF9F43", "#7F65B8"])}
        </div>

        <!-- Popular Topics -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Популярные темы обучения</div>
          ${
            !topics.length
              ? `<div class="adm-empty-chart">Пока нет взаимодействий с темами</div>`
              : `<div class="adm-bars-list">
                  ${topics
                    .map((tp) => {
                      const pct = Math.round(((tp.interactions || 0) / maxTopicCnt) * 100);
                      return `
                        <div class="adm-hbar-row">
                          <div class="adm-hbar-head">
                            <span>${escapeHtml(tp.title)}</span>
                            <strong class="tabular">${tp.interactions}</strong>
                          </div>
                          <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${pct}%"></div></div>
                        </div>`;
                    })
                    .join("")}
                </div>`
          }
        </div>
      `;

      renderShell(bodyHtml);
      flowRoot.querySelectorAll("[data-adm-period]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const p = btn.dataset.admPeriod;
          if (p === activePeriod) return;
          haptic("selection");
          activePeriod = p;
          loadStats();
        })
      );
    } catch (err) {
      renderShell(`<div class="adm-loading" style="color:var(--error)">Ошибка загрузки аналитики: ${escapeHtml(err.message)}</div>`);
    }
  }

  async function loadUsersList() {
    renderShell(`
      <div class="adm-search-wrap">
        <input type="search" id="adm-user-search" class="scrollify-input" placeholder="Поиск по Telegram ID, @username или Scrollify ID..." value="${escapeHtml(searchQuery)}" />
      </div>
      <div id="adm-users-results" class="adm-loading">Загрузка списка...</div>
    `);

    const input = flowRoot.querySelector("#adm-user-search");
    input?.addEventListener("input", () => {
      searchQuery = input.value;
      clearTimeout(searchDebounce);
      searchDebounce = setTimeout(() => fetchAndPaintUsers(), 220);
    });

    await fetchAndPaintUsers();
  }

  async function fetchAndPaintUsers() {
    const box = flowRoot.querySelector("#adm-users-results");
    if (!box) return;
    try {
      const res = await api.adminUsers(searchQuery, 0, 40);
      const items = res.items || [];
      if (!items.length) {
        box.innerHTML = `<div class="adm-empty-chart">Пользователи не найдены</div>`;
        return;
      }
      box.className = "adm-users-list";
      box.innerHTML = `
        <div style="font-size:12px;color:var(--text-secondary);margin-bottom:6px">Найдено: <strong class="tabular">${res.total}</strong></div>
        ${items
          .map((u) => {
            const subBadge = u.subscription?.active
              ? u.subscription.source === "gift"
                ? `<span class="adm-badge is-gift">🎁 Gift</span>`
                : `<span class="adm-badge is-prem">⭐ Premium</span>`
              : `<span class="adm-badge is-free">Free</span>`;
            const initials = (u.first_name || u.display_name || "S").slice(0, 1).toUpperCase();
            return `
              <button type="button" class="adm-user-row" data-open-user="${u.id}">
                <div class="adm-user-avatar">
                  ${u.avatar_url ? `<img src="${escapeHtml(u.avatar_url)}" alt="" />` : `<span>${escapeHtml(initials)}</span>`}
                </div>
                <div class="adm-user-meta">
                  <div class="adm-user-name">${escapeHtml(u.display_name)} ${u.username ? `<span class="adm-subname">(${escapeHtml(u.first_name)})</span>` : ""}</div>
                  <div class="adm-user-ids tabular">ID ${escapeHtml(u.scrollify_id)} · TG ${u.telegram_id}</div>
                </div>
                <div style="display:flex;align-items:center;gap:6px">
                  ${subBadge}
                  <span style="color:var(--text-tertiary)">›</span>
                </div>
              </button>`;
          })
          .join("")}
      `;

      box.querySelectorAll("[data-open-user]").forEach((row) =>
        row.addEventListener("click", () => {
          haptic("light");
          selectedUserId = Number(row.dataset.openUser);
          loadUserDetail(selectedUserId);
        })
      );
    } catch (err) {
      box.innerHTML = `<div class="adm-loading" style="color:var(--error)">${escapeHtml(err.message)}</div>`;
    }
  }

  async function loadUserDetail(userId) {
    renderShell(`<div class="adm-loading">Загрузка профиля пользователя...</div>`);
    try {
      const u = await api.adminUserDetail(userId);
      const pr = u.progress || {};
      const pet = u.pet || {};
      const sub = u.subscription || {};
      let chosenDays = 30;

      const subStatusText = sub.active
        ? `Premium активна (${sub.source === "gift" ? "подарок" : "оплата"}) до ${fmtDateTime(sub.expires_at)}`
        : sub.status === "expired"
        ? `Истекла (${fmtDateTime(sub.expires_at)})`
        : "Бесплатный тариф";

      renderShell(`
        <button type="button" class="btn-ghost" style="align-self:flex-start;margin-bottom:8px;padding-left:0" data-back-users>← К списку пользователей</button>

        <div class="adm-panel-card">
          <div style="display:flex;align-items:center;gap:12px">
            <div class="adm-user-avatar" style="width:52px;height:52px;font-size:20px">
              ${u.avatar_url ? `<img src="${escapeHtml(u.avatar_url)}" alt="" />` : `<span>${escapeHtml((u.first_name || "S").slice(0, 1).toUpperCase())}</span>`}
            </div>
            <div style="min-width:0;flex:1">
              <div style="font-size:17px;font-weight:600">${escapeHtml(u.display_name)}</div>
              <div class="tabular" style="font-size:12.5px;color:var(--text-secondary)">Scrollify ID: ${escapeHtml(u.scrollify_id)} · TG: ${u.telegram_id}</div>
            </div>
          </div>
          <div class="adm-mini-grid" style="margin-top:12px">
            <div class="adm-mini-item"><span>Регистрация</span><strong class="tabular">${fmtDateTime(u.created_at)}</strong></div>
            <div class="adm-mini-item"><span>Активность</span><strong class="tabular">${fmtDateTime(u.last_active_at)}</strong></div>
            <div class="adm-mini-item"><span>Подписка</span><strong>${escapeHtml(subStatusText)}</strong></div>
            <div class="adm-mini-item"><span>Апельсины</span><strong class="tabular">🍊 ${u.oranges_balance ?? 0}</strong></div>
          </div>
        </div>

        <!-- Grant Free Subscription Gift Card -->
        <div class="adm-panel-card adm-gift-card">
          <div class="adm-card-title">🎁 Подарить Scrollify Premium</div>
          <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:10px">
            Если подписка уже активна, подаренные дни прибавятся к оставшемуся сроку. Подарок не учитывается в доходе Stars.
          </p>
          <div class="adm-gift-presets">
            ${[7, 30, 90]
              .map(
                (d) => `<button type="button" class="adm-period-chip ${d === 30 ? "is-active" : ""}" data-gift-preset="${d}">${d} дней</button>`
              )
              .join("")}
          </div>
          <div style="display:flex;gap:8px;margin-top:10px">
            <input type="number" min="1" max="3650" id="adm-gift-days" class="scrollify-input" style="flex:1" value="30" placeholder="Дней (1..3650)" />
          </div>
          <input type="text" maxlength="200" id="adm-gift-note" class="scrollify-input" style="margin-top:8px" placeholder="Необязательное сообщение (например: Спасибо за актив!)" />
          <button type="button" class="btn btn-primary btn-full" style="margin-top:10px" id="adm-send-gift-btn">
            🎁 Подарить подписку на 30 дней
          </button>
        </div>

        <!-- Learning Progress -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Образовательный прогресс (${escapeHtml((pr.direction || "").toUpperCase())})</div>
          <div class="adm-mini-grid">
            <div class="adm-mini-item"><span>Уровень</span><strong>${escapeHtml(pr.level || "A1")}</strong></div>
            <div class="adm-mini-item"><span>Освоено карточек</span><strong class="tabular">${pr.mastered ?? 0} / ${pr.materials_seen ?? 0}</strong></div>
            <div class="adm-mini-item"><span>Верно / Ошибок</span><strong class="tabular">${pr.correct ?? 0} / ${pr.wrong ?? 0} (${pr.accuracy_pct ?? 0}%)</strong></div>
            <div class="adm-mini-item"><span>Свайпы / Серия</span><strong class="tabular">${pr.total_swipes ?? 0} · 🔥 ${pr.current_streak ?? 0}</strong></div>
          </div>
        </div>

        <!-- Virtual Pet -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Питомец капибара</div>
          <div style="display:flex;align-items:center;gap:12px">
            <img src="${escapeHtml(pet.image || "/assets/pet/stages/stage_1.png")}" alt="" style="width:62px;height:62px;object-fit:contain" data-safe-pet />
            <div>
              <div style="font-weight:600">${escapeHtml(pet.name || "Имя ещё не выбрано")}</div>
              <div style="font-size:13px;color:var(--text-secondary)">Стадия ${pet.stage ?? 1}/8 · ${escapeHtml(pet.stage_name || "")}</div>
              <div class="tabular" style="font-size:12px;color:var(--text-tertiary)">${pet.xp ?? 0} XP</div>
            </div>
          </div>
        </div>

        <!-- Achievements -->
        <div class="adm-panel-card">
          <div class="adm-card-title">Достижения (${(u.achievements || []).length}/${u.achievements_total ?? 8})</div>
          ${
            !(u.achievements || []).length
              ? `<div style="font-size:13px;color:var(--text-secondary)">Пока нет открытых достижений</div>`
              : `<div class="adm-ach-chips">
                  ${u.achievements
                    .map(
                      (a) => `
                    <span class="adm-ach-chip">
                      <img src="${escapeHtml(a.image || "")}" alt="" style="width:18px;height:18px;object-fit:contain" />
                      <span>${escapeHtml(a.title)}</span>
                    </span>`
                    )
                    .join("")}
                </div>`
          }
        </div>

        <!-- Purchase & Gift History -->
        <div class="adm-panel-card">
          <div class="adm-card-title">История покупок (${(u.purchases || []).length})</div>
          ${
            !(u.purchases || []).length
              ? `<div style="font-size:13px;color:var(--text-secondary)">Покупок нет</div>`
              : `<div class="adm-history-list">
                  ${u.purchases
                    .map(
                      (p) => `
                    <div class="adm-history-row">
                      <span>⭐ ${p.stars} Stars (${p.days} дн.)${p.is_sandbox ? " · Sandbox" : ""}</span>
                      <span class="tabular" style="color:var(--text-secondary)">${fmtDateTime(p.created_at)}</span>
                    </div>`
                    )
                    .join("")}
                </div>`
          }
        </div>

        <div class="adm-panel-card">
          <div class="adm-card-title">Полученные подарки (${(u.gifts_received || []).length})</div>
          ${
            !(u.gifts_received || []).length
              ? `<div style="font-size:13px;color:var(--text-secondary)">Подарков ещё не было</div>`
              : `<div class="adm-history-list">
                  ${u.gifts_received
                    .map(
                      (g) => `
                    <div class="adm-history-row">
                      <span>🎁 +${g.days} дн. от ${escapeHtml(g.sender_username ? "@" + g.sender_username : g.sender_display_name)}</span>
                      <span class="tabular" style="color:var(--text-secondary)">${g.claimed_at ? "Получен" : "Ожидает"} · ${fmtDate(g.created_at)}</span>
                    </div>`
                    )
                    .join("")}
                </div>`
          }
        </div>
      `);

      flowRoot.querySelectorAll("[data-safe-pet]").forEach((el) => attachSafeImgFallback(el, "mascot"));
      flowRoot.querySelector("[data-back-users]")?.addEventListener("click", () => {
        haptic("light");
        selectedUserId = null;
        loadUsersList();
      });

      const daysInput = flowRoot.querySelector("#adm-gift-days");
      const sendBtn = flowRoot.querySelector("#adm-send-gift-btn");

      function syncSendBtnLabel() {
        const val = Math.max(1, parseInt(daysInput?.value || "30", 10) || 30);
        chosenDays = val;
        if (sendBtn) sendBtn.textContent = `🎁 Подарить подписку на ${val} дн.`;
        flowRoot.querySelectorAll("[data-gift-preset]").forEach((b) => {
          b.classList.toggle("is-active", Number(b.dataset.giftPreset) === val);
        });
      }

      flowRoot.querySelectorAll("[data-gift-preset]").forEach((btn) =>
        btn.addEventListener("click", () => {
          haptic("selection");
          if (daysInput) daysInput.value = btn.dataset.giftPreset;
          syncSendBtnLabel();
        })
      );
      daysInput?.addEventListener("input", syncSendBtnLabel);

      sendBtn?.addEventListener("click", async () => {
        const days = parseInt(daysInput?.value || "0", 10);
        if (!Number.isFinite(days) || days < 1 || days > 3650) {
          showToast({ title: "Ошибка", subtitle: "Укажите срок от 1 до 3650 дней" });
          return;
        }
        sendBtn.disabled = true;
        haptic("medium");
        try {
          const note = flowRoot.querySelector("#adm-gift-note")?.value?.trim() || null;
          await api.adminSendGift({ user_id: u.id, days, note });
          haptic("success");
          showToast({
            title: "Подарок отправлен!",
            subtitle: `${u.display_name} получил(а) +${days} дн. Scrollify Premium`,
          });
          await loadUserDetail(u.id);
        } catch (err) {
          showToast({ title: "Ошибка", subtitle: err.message });
          sendBtn.disabled = false;
        }
      });
    } catch (err) {
      renderShell(`<div class="adm-loading" style="color:var(--error)">${escapeHtml(err.message)}</div>`);
    }
  }

  async function loadGiftHistory() {
    renderShell(`<div class="adm-loading">Загрузка истории подаренных подписок...</div>`);
    try {
      const res = await api.adminGifts(80);
      const items = res.items || [];
      renderShell(`
        <div class="adm-panel-card">
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">
            <div class="adm-card-title" style="margin:0">История подаренных подписок</div>
            <button type="button" class="btn-ghost" style="font-size:13px;color:var(--brand-primary)" data-go-users>+ Подарить</button>
          </div>
          <p style="font-size:12px;color:var(--text-secondary);margin-bottom:10px">
            Подаренные админом подписки сохраняются в журнале и не учитываются в покупках и доходе Telegram Stars.
          </p>
          ${
            !items.length
              ? `<div class="adm-empty-chart">Подаренных подписок пока нет. Откройте пользователя во вкладке «Пользователи», чтобы подарить Premium.</div>`
              : `<div class="adm-history-list">
                  ${items
                    .map(
                      (g) => `
                    <button type="button" class="adm-gift-hist-row" data-open-recipient="${g.recipient_user_id}">
                      <div style="text-align:left">
                        <div style="font-weight:600;font-size:14px">
                          🎁 ${escapeHtml(g.recipient_display_name || "TG " + g.recipient_telegram_id)}
                          <span style="color:var(--brand-primary)">+${g.days} дн.</span>
                        </div>
                        <div style="font-size:12px;color:var(--text-secondary)">
                          От: ${escapeHtml(g.sender_username ? "@" + g.sender_username : g.sender_display_name)} · ${escapeHtml(g.gift_type === "admin_gift" ? "Админ" : "Пользователь")}
                        </div>
                      </div>
                      <div style="text-align:right">
                        <span class="adm-badge ${g.claimed_at ? "is-prem" : "is-gift"}">${g.claimed_at ? "Получен" : "Ожидает"}</span>
                        <div class="tabular" style="font-size:11px;color:var(--text-tertiary);margin-top:3px">${fmtDateTime(g.created_at)}</div>
                      </div>
                    </button>`
                    )
                    .join("")}
                </div>`
          }
        </div>
      `);

      flowRoot.querySelector("[data-go-users]")?.addEventListener("click", () => {
        haptic("light");
        activeSection = "users";
        loadCurrentSection();
      });
      flowRoot.querySelectorAll("[data-open-recipient]").forEach((btn) =>
        btn.addEventListener("click", () => {
          haptic("light");
          activeSection = "users";
          selectedUserId = Number(btn.dataset.openRecipient);
          loadUserDetail(selectedUserId);
        })
      );
    } catch (err) {
      renderShell(`<div class="adm-loading" style="color:var(--error)">${escapeHtml(err.message)}</div>`);
    }
  }

  function loadCurrentSection() {
    if (activeSection === "users") {
      if (selectedUserId) loadUserDetail(selectedUserId);
      else loadUsersList();
    } else if (activeSection === "gifts") {
      loadGiftHistory();
    } else {
      loadStats();
    }
  }

  loadCurrentSection();
}

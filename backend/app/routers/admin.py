"""
Admin-only analytics, user management and subscription gifting.

Every endpoint depends on `require_admin`, which verifies the caller's Telegram ID
(from HMAC-verified initData) against ADMIN_TELEGRAM_IDS on the server.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select, String, cast
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import (
    DailyUsage,
    DiagnosticResult,
    MaterialProgress,
    PetState,
    Subscription,
    SubscriptionGift,
    SubscriptionPurchase,
    User,
    UserAchievement,
    utcnow,
)
from backend.app.security import require_admin
from backend.app.services.adaptive import LEVEL_CEFR, get_user_declared_level
from backend.app.services.content_loader import get_content_store
from backend.app.services.economy import compute_pet_stage
from backend.app.services.gifts import (
    MAX_GIFT_DAYS,
    MIN_GIFT_DAYS,
    can_send_gift,
    grant_subscription_gift,
    serialize_gift,
)
from backend.app.services.limits import user_local_date

router = APIRouter(prefix="/api/admin", tags=["admin"])

PERIOD_DAYS = {"today": 1, "7d": 7, "30d": 30, "all": None}


def _aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _is_active_sub(sub: Subscription | None, now: datetime) -> bool:
    if not sub or sub.status != "active" or sub.expires_at is None:
        return False
    return _aware(sub.expires_at) > now


def _pct(num: float, den: float) -> float:
    return round((num / den) * 100.0, 1) if den else 0.0


def _date_range(start: date, end: date) -> list[date]:
    out = []
    cur = start
    while cur <= end:
        out.append(cur)
        cur += timedelta(days=1)
    return out


@router.get("/me")
async def admin_me(admin: User = Depends(require_admin)) -> dict:
    return {"is_admin": True, "telegram_id": admin.telegram_id, "can_gift": True}


@router.get("/stats")
async def admin_stats(
    period: str = Query(default="7d"),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if period not in PERIOD_DAYS:
        raise HTTPException(status_code=422, detail="period must be one of today|7d|30d|all")

    now = utcnow()
    today = now.date()
    days = PERIOD_DAYS[period]
    period_start_dt = (
        datetime.combine(today - timedelta(days=days - 1), datetime.min.time(), tzinfo=timezone.utc)
        if days
        else None
    )
    period_start_str = period_start_dt.date().isoformat() if period_start_dt else None

    users = (await db.execute(select(User))).scalars().all()
    subs = {s.user_id: s for s in (await db.execute(select(Subscription))).scalars().all()}
    total_users = len(users)
    user_by_id = {u.id: u for u in users}

    # ---- Registrations ----
    def in_period(dt: datetime | None) -> bool:
        if dt is None:
            return False
        return period_start_dt is None or _aware(dt) >= period_start_dt

    new_users = [u for u in users if in_period(u.created_at)]

    # ---- Activity (DailyUsage rows = one row per user per active local day) ----
    usage_rows = (await db.execute(select(DailyUsage.user_id, DailyUsage.local_date, DailyUsage.swipes_count))).all()
    active_days_by_user: dict[int, set[str]] = defaultdict(set)
    for uid, ld, _sw in usage_rows:
        active_days_by_user[uid].add(ld)

    def active_since(n_days: int) -> int:
        cutoff = (today - timedelta(days=n_days - 1)).isoformat()
        return sum(1 for days_set in active_days_by_user.values() if any(d >= cutoff for d in days_set))

    # last_active_at complements DailyUsage for users who opened app without creating usage rows
    def active_by_last_seen(n_days: int) -> int:
        cutoff = now - timedelta(days=n_days)
        return sum(1 for u in users if _aware(u.last_active_at) and _aware(u.last_active_at) >= cutoff)

    dau = max(active_since(1), active_by_last_seen(1))
    wau = max(active_since(7), active_by_last_seen(7))
    mau = max(active_since(30), active_by_last_seen(30))

    period_usage = [r for r in usage_rows if period_start_str is None or r[1] >= period_start_str]
    period_active_users = {r[0] for r in period_usage}
    period_swipes = sum(int(r[2] or 0) for r in period_usage)

    # ---- Subscriptions ----
    active_subs = [s for s in subs.values() if _is_active_sub(s, now)]
    active_count = len(active_subs)
    active_gifted = sum(1 for s in active_subs if (s.source or "") == "gift")
    expired_count = sum(
        1 for s in subs.values()
        if (s.status == "expired") or (s.status == "active" and s.expires_at and _aware(s.expires_at) <= now)
    )
    free_count = total_users - active_count

    gifts = (await db.execute(select(SubscriptionGift))).scalars().all()
    gifts_period = [g for g in gifts if in_period(g.created_at)]

    purchases = (await db.execute(select(SubscriptionPurchase))).scalars().all()
    real_purchases = [p for p in purchases if not p.is_sandbox]
    purchases_period = [p for p in real_purchases if in_period(p.created_at)]
    sandbox_period = [p for p in purchases if p.is_sandbox and in_period(p.created_at)]
    revenue_period = sum(p.stars_amount for p in purchases_period)
    revenue_all = sum(p.stars_amount for p in real_purchases)
    payers_all = {p.user_id for p in real_purchases}

    if period_start_dt is None:
        conv_base = total_users
        conv_payers = len(payers_all)
    else:
        cohort_ids = {u.id for u in new_users}
        conv_base = len(cohort_ids) or 0
        conv_payers = len({p.user_id for p in real_purchases if p.user_id in cohort_ids})
    conversion = _pct(conv_payers, conv_base)

    # ---- Learning ----
    progress_rows = (
        await db.execute(
            select(
                MaterialProgress.user_id,
                MaterialProgress.topic_id,
                MaterialProgress.direction,
                MaterialProgress.attempts_count,
                MaterialProgress.correct_count,
                MaterialProgress.wrong_count,
                MaterialProgress.last_seen_at,
            )
        )
    ).all()
    period_progress = [r for r in progress_rows if in_period(r[6])]
    completed_tasks = sum(1 for r in period_progress if int(r[3] or 0) > 0)
    correct_sum = sum(int(r[4] or 0) for r in period_progress)
    wrong_sum = sum(int(r[5] or 0) for r in period_progress)
    learners = period_active_users | {r[0] for r in period_progress}
    denom_users = len(learners) or 1

    store = get_content_store()
    topic_counter: Counter = Counter()
    topic_dir: dict[str, str] = {}
    for r in period_progress:
        topic_counter[r[1]] += 1
        topic_dir.setdefault(r[1], r[2])
    popular_topics = []
    for tid, cnt in topic_counter.most_common(8):
        t = store.topic(topic_dir.get(tid, "ru_en"), tid) or {}
        popular_topics.append(
            {
                "topic_id": tid,
                "title": t.get("title_ru") or t.get("title_en") or tid,
                "direction": topic_dir.get(tid),
                "interactions": cnt,
            }
        )

    # ---- Distributions ----
    lang_counter = Counter("Изучают английский (RU→EN)" if u.ui_language == "ru" else "Learn Russian (EN→RU)" for u in users)
    latest_diag: dict[tuple[int, str], int] = {}
    for d in (
        await db.execute(
            select(DiagnosticResult.user_id, DiagnosticResult.direction, DiagnosticResult.estimated_level, DiagnosticResult.created_at)
            .order_by(DiagnosticResult.created_at.asc())
        )
    ).all():
        latest_diag[(d[0], d[1])] = int(d[2] or 1)
    level_counter: Counter = Counter()
    for u in users:
        lvl = latest_diag.get((u.id, u.direction)) or get_user_declared_level(u, u.direction)
        level_counter[LEVEL_CEFR.get(lvl, LEVEL_CEFR[1])[0]] += 1

    # ---- Retention D1 / D7 / D30 (cohort: registered within period and old enough) ----
    def retention(n: int) -> dict:
        eligible = 0
        retained = 0
        for u in users:
            created = _aware(u.created_at)
            if created is None or (now - created) < timedelta(days=n):
                continue
            if period_start_dt is not None and created < period_start_dt - timedelta(days=n):
                # for bounded periods use cohorts that registered up to n days before window start
                continue
            eligible += 1
            reg_local = date.fromisoformat(user_local_date(u, created))
            target = (reg_local + timedelta(days=n)).isoformat()
            days_set = active_days_by_user.get(u.id, set())
            if n == 1:
                hit = target in days_set
            else:
                # rolling: active on day n or later
                hit = any(d >= target for d in days_set)
            retained += 1 if hit else 0
        return {"eligible": eligible, "retained": retained, "rate": _pct(retained, eligible)}

    # ---- Time series for charts ----
    series_days = 14 if period in ("today", "7d") else 30
    if period == "all" and users:
        first = min(_aware(u.created_at) for u in users if u.created_at).date()
        series_days = max(14, min(90, (today - first).days + 1))
    s_dates = _date_range(today - timedelta(days=series_days - 1), today)
    new_by_day = Counter(_aware(u.created_at).date().isoformat() for u in users if u.created_at)
    active_by_day: Counter = Counter()
    for uid, days_set in active_days_by_user.items():
        for d in days_set:
            active_by_day[d] += 1
    rev_by_day: Counter = Counter()
    for p in real_purchases:
        rev_by_day[_aware(p.created_at).date().isoformat()] += p.stars_amount
    series = [
        {
            "date": d.isoformat(),
            "new_users": new_by_day.get(d.isoformat(), 0),
            "active_users": active_by_day.get(d.isoformat(), 0),
            "revenue_stars": rev_by_day.get(d.isoformat(), 0),
        }
        for d in s_dates
    ]

    return {
        "period": period,
        "generated_at": now.isoformat(),
        "users": {
            "total": total_users,
            "new": len(new_users),
            "dau": dau,
            "wau": wau,
            "mau": mau,
            "free": free_count,
            "period_active": len(learners),
        },
        "subscriptions": {
            "active": active_count,
            "active_paid": active_count - active_gifted,
            "active_gifted": active_gifted,
            "expired": expired_count,
            "gifted_total": len(gifts),
            "gifted_period": len(gifts_period),
            "gifted_days_period": sum(g.days for g in gifts_period),
            "purchases_period": len(purchases_period),
            "purchases_total": len(real_purchases),
            "sandbox_purchases_period": len(sandbox_period),
            "conversion_pct": conversion,
            "conversion_base": conv_base,
            "conversion_payers": conv_payers,
        },
        "revenue": {
            "stars_period": revenue_period,
            "stars_all_time": revenue_all,
            "note": "Gifted subscriptions and sandbox test payments are excluded from revenue.",
        },
        "learning": {
            "avg_swipes_per_user": round(period_swipes / denom_users, 1) if learners else 0.0,
            "avg_tasks_per_user": round(completed_tasks / denom_users, 1) if learners else 0.0,
            "total_swipes": period_swipes,
            "completed_tasks": completed_tasks,
            "accuracy_pct": _pct(correct_sum, correct_sum + wrong_sum),
            "correct": correct_sum,
            "wrong": wrong_sum,
        },
        "popular_topics": popular_topics,
        "languages": [{"label": k, "count": v} for k, v in lang_counter.most_common()],
        "levels": [{"label": k, "count": level_counter.get(k, 0)} for k in ("A1", "A2", "B1", "B2+")],
        "retention": {"d1": retention(1), "d7": retention(7), "d30": retention(30)},
        "series": series,
    }


def _user_row(u: User, sub: Subscription | None, now: datetime) -> dict:
    active = _is_active_sub(sub, now)
    return {
        "id": u.id,
        "scrollify_id": u.scrollify_id,
        "telegram_id": u.telegram_id,
        "username": u.username,
        "first_name": u.first_name,
        "display_name": u.display_name,
        "avatar_url": u.avatar_url,
        "ui_language": u.ui_language,
        "created_at": u.created_at.isoformat() if u.created_at else None,
        "last_active_at": u.last_active_at.isoformat() if u.last_active_at else None,
        "subscription": {
            "active": active,
            "status": ("active" if active else (sub.status if sub else "free")),
            "source": (sub.source if sub else "free") or "free",
            "expires_at": sub.expires_at.isoformat() if sub and sub.expires_at else None,
        },
    }


@router.get("/users")
async def admin_users(
    q: str = Query(default="", max_length=64),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=30, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    now = utcnow()
    stmt = select(User)
    query = q.strip().lstrip("@")
    if query:
        like = f"%{query.lower()}%"
        conds = [
            func.lower(User.username).like(like),
            User.scrollify_id.like(f"%{query}%"),
            func.lower(User.first_name).like(like),
            cast(User.telegram_id, String).like(f"%{query}%"),
        ]
        if query.isdigit():
            conds.append(User.telegram_id == int(query))
        stmt = stmt.where(or_(*conds))
    total = int(await db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
    users = (
        await db.execute(stmt.order_by(User.last_active_at.desc()).offset(offset).limit(limit))
    ).scalars().all()
    ids = [u.id for u in users]
    subs = {
        s.user_id: s
        for s in (await db.execute(select(Subscription).where(Subscription.user_id.in_(ids or [-1])))).scalars().all()
    }
    return {"total": total, "offset": offset, "limit": limit, "items": [_user_row(u, subs.get(u.id), now) for u in users]}


@router.get("/users/{user_id}")
async def admin_user_detail(
    user_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    now = utcnow()
    u = await db.scalar(select(User).where(User.id == user_id))
    if u is None:
        raise HTTPException(status_code=404, detail="User not found.")
    sub = await db.scalar(select(Subscription).where(Subscription.user_id == u.id))
    pet = await db.scalar(select(PetState).where(PetState.user_id == u.id))
    store = get_content_store()

    prog = (
        await db.execute(
            select(
                func.count(MaterialProgress.id),
                func.coalesce(func.sum(MaterialProgress.correct_count), 0),
                func.coalesce(func.sum(MaterialProgress.wrong_count), 0),
            ).where(MaterialProgress.user_id == u.id)
        )
    ).one()
    mastered = int(
        await db.scalar(
            select(func.count(MaterialProgress.id)).where(
                MaterialProgress.user_id == u.id, MaterialProgress.is_mastered.is_(True)
            )
        )
        or 0
    )
    active_days = int(await db.scalar(select(func.count(DailyUsage.id)).where(DailyUsage.user_id == u.id)) or 0)
    lvl = get_user_declared_level(u, u.direction)
    diag = await db.scalar(
        select(DiagnosticResult)
        .where(DiagnosticResult.user_id == u.id, DiagnosticResult.direction == u.direction)
        .order_by(DiagnosticResult.created_at.desc())
        .limit(1)
    )
    if diag:
        lvl = diag.estimated_level

    defs = {a["id"]: a for a in store.economy.get("achievements", [])}
    ach_rows = (
        await db.execute(select(UserAchievement).where(UserAchievement.user_id == u.id).order_by(UserAchievement.unlocked_at.asc()))
    ).scalars().all()
    achievements = [
        {
            "id": a.achievement_id,
            "title": defs.get(a.achievement_id, {}).get("title_ru", a.achievement_id),
            "image": defs.get(a.achievement_id, {}).get("image"),
            "unlocked_at": a.unlocked_at.isoformat() if a.unlocked_at else None,
        }
        for a in ach_rows
    ]

    purchases = (
        await db.execute(
            select(SubscriptionPurchase).where(SubscriptionPurchase.user_id == u.id).order_by(SubscriptionPurchase.created_at.desc())
        )
    ).scalars().all()
    gifts = (
        await db.execute(
            select(SubscriptionGift).where(SubscriptionGift.recipient_user_id == u.id).order_by(SubscriptionGift.created_at.desc())
        )
    ).scalars().all()

    stage_num, stage_meta, next_stage = compute_pet_stage(pet.xp if pet else 0)
    correct, wrong = int(prog[1] or 0), int(prog[2] or 0)

    return {
        **_user_row(u, sub, now),
        "progress": {
            "direction": u.direction,
            "level": LEVEL_CEFR.get(lvl, LEVEL_CEFR[1])[0],
            "materials_seen": int(prog[0] or 0),
            "mastered": mastered,
            "correct": correct,
            "wrong": wrong,
            "accuracy_pct": _pct(correct, correct + wrong),
            "total_swipes": u.total_swipes,
            "current_streak": u.current_streak,
            "max_streak": u.max_streak,
            "active_days": active_days,
        },
        "purchases": [
            {
                "id": p.id,
                "stars": p.stars_amount,
                "days": p.duration_days,
                "is_sandbox": p.is_sandbox,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in purchases
        ],
        "gifts_received": [serialize_gift(g) for g in gifts],
        "achievements": achievements,
        "achievements_total": len(defs),
        "pet": {
            "name": pet.name if pet else None,
            "stage": stage_num,
            "stage_name": stage_meta.get("name_ru"),
            "xp": pet.xp if pet else 0,
            "next_stage_xp": next_stage.get("min_xp") if next_stage else None,
            "image": stage_meta.get("image") or f"/assets/pet/stages/stage_{stage_num}.png",
        },
        "oranges_balance": u.oranges_balance,
    }


class GiftPayload(BaseModel):
    user_id: int
    days: int = Field(ge=MIN_GIFT_DAYS, le=MAX_GIFT_DAYS)
    note: str | None = Field(default=None, max_length=240)


@router.post("/gifts")
async def admin_send_gift(
    body: GiftPayload,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not can_send_gift(admin):
        raise HTTPException(status_code=403, detail="Gifting is not allowed for this account.")
    recipient = await db.scalar(select(User).where(User.id == body.user_id))
    if recipient is None:
        raise HTTPException(status_code=404, detail="Recipient not found.")
    gift = await grant_subscription_gift(db, admin, recipient, body.days, gift_type="admin_gift", note=body.note)
    await db.commit()
    return {"ok": True, "gift": serialize_gift(gift)}


@router.get("/gifts")
async def admin_gift_history(
    limit: int = Query(default=50, ge=1, le=200),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    rows = (
        await db.execute(select(SubscriptionGift).order_by(SubscriptionGift.created_at.desc()).limit(limit))
    ).scalars().all()
    rec_ids = {g.recipient_user_id for g in rows}
    recipients = {
        u.id: u for u in (await db.execute(select(User).where(User.id.in_(rec_ids or {-1})))).scalars().all()
    }
    items = []
    for g in rows:
        r = recipients.get(g.recipient_user_id)
        items.append({**serialize_gift(g), "recipient_display_name": r.display_name if r else None})
    return {"items": items}

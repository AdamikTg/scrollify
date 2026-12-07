from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)
    scrollify_id: Mapped[str] = mapped_column(String(7), unique=True, index=True, nullable=False)

    username: Mapped[str | None] = mapped_column(String(128), nullable=True)
    first_name: Mapped[str] = mapped_column(String(128), default="Learner")
    last_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    ui_language: Mapped[str] = mapped_column(String(8), default="ru")  # "ru" -> learn EN; "en" -> learn RU
    theme: Mapped[str] = mapped_column(String(16), default="light")  # "light" | "dark"
    age_group: Mapped[str | None] = mapped_column(String(32), nullable=True)

    declared_level_ru_en: Mapped[int] = mapped_column(Integer, default=1)  # 1..4
    declared_level_en_ru: Mapped[int] = mapped_column(Integer, default=1)  # 1..4

    tts_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    reduced_motion: Mapped[bool] = mapped_column(Boolean, default=False)
    timezone_offset_min: Mapped[int] = mapped_column(Integer, default=180)  # e.g. UTC+3 = 180
    timezone_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    paywall_seen: Mapped[bool] = mapped_column(Boolean, default=False)
    diagnostic_completed_ru_en: Mapped[bool] = mapped_column(Boolean, default=False)
    diagnostic_completed_en_ru: Mapped[bool] = mapped_column(Boolean, default=False)

    feed_position_ru_en: Mapped[int] = mapped_column(Integer, default=0)
    feed_position_en_ru: Mapped[int] = mapped_column(Integer, default=0)
    feed_last_card_ru_en: Mapped[str | None] = mapped_column(String(64), nullable=True)
    feed_last_card_en_ru: Mapped[str | None] = mapped_column(String(64), nullable=True)

    current_streak: Mapped[int] = mapped_column(Integer, default=0)
    max_streak: Mapped[int] = mapped_column(Integer, default=0)
    total_swipes: Mapped[int] = mapped_column(Integer, default=0)
    total_correct_answers: Mapped[int] = mapped_column(Integer, default=0)
    total_unique_saves: Mapped[int] = mapped_column(Integer, default=0)
    oranges_balance: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    subscription: Mapped[Subscription | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    pet: Mapped[PetState | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def direction(self) -> str:
        return "ru_en" if self.ui_language == "ru" else "en_ru"

    @property
    def display_name(self) -> str:
        if self.username:
            return f"@{self.username}"
        return self.first_name or "Learner"


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="free")  # free | active | expired
    source: Mapped[str] = mapped_column(String(24), default="free")  # free | paid | gift
    plan: Mapped[str] = mapped_column(String(32), default="premium_30d")
    stars_paid: Mapped[int] = mapped_column(Integer, default=0)
    telegram_payment_charge_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped[User] = relationship(back_populates="subscription")


class DailyUsage(Base):
    __tablename__ = "daily_usage"
    __table_args__ = (UniqueConstraint("user_id", "local_date", name="uq_daily_user_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    local_date: Mapped[str] = mapped_column(String(10), index=True, nullable=False)  # YYYY-MM-DD
    swipes_count: Mapped[int] = mapped_column(Integer, default=0)
    mood: Mapped[str | None] = mapped_column(String(16), nullable=True)  # ideal|good|tired|angry|bad|skipped
    mood_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    oranges_earned_today: Mapped[int] = mapped_column(Integer, default=0)


class DiagnosticResult(Base):
    __tablename__ = "diagnostic_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    estimated_level: Mapped[int] = mapped_column(Integer, default=1)
    cefr_label: Mapped[str] = mapped_column(String(16), default="A1")
    skills_json: Mapped[dict] = mapped_column(JSON, default=dict)
    strengths_json: Mapped[list] = mapped_column(JSON, default=list)
    recommended_topics_json: Mapped[list] = mapped_column(JSON, default=list)
    route_json: Mapped[list] = mapped_column(JSON, default=list)
    answers_json: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MaterialProgress(Base):
    __tablename__ = "material_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "material_id", name="uq_progress_user_dir_mat"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    material_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    material_format: Mapped[str] = mapped_column(String(32), default="word_intro")
    skill: Mapped[str] = mapped_column(String(32), default="vocabulary")

    seen_count: Mapped[int] = mapped_column(Integer, default=0)
    attempts_count: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    hints_used_total: Mapped[int] = mapped_column(Integer, default=0)
    consecutive_correct: Mapped[int] = mapped_column(Integer, default=0)
    mastery_score: Mapped[int] = mapped_column(Integer, default=0)  # 0..100
    is_mastered: Mapped[bool] = mapped_column(Boolean, default=False)

    last_rewarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SavedMaterial(Base):
    __tablename__ = "saved_materials"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "material_id", name="uq_saved_user_dir_mat"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    material_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    saved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UniqueSaveHistory(Base):
    """Tracks distinct material_ids ever saved by a user so free users can unlock save achievements over time."""

    __tablename__ = "unique_save_history"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "material_id", name="uq_unique_save_hist"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    material_id: Mapped[str] = mapped_column(String(64), nullable=False)
    first_saved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PetState(Base):
    __tablename__ = "pet_states"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(48), nullable=True)
    stage: Mapped[int] = mapped_column(Integer, default=1)  # 1..8
    xp: Mapped[int] = mapped_column(Integer, default=0)
    feed_count: Mapped[int] = mapped_column(Integer, default=0)
    last_fed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_petted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    equipped_accessories_json: Mapped[dict] = mapped_column(JSON, default=dict)  # {"head": id, "eyes": id, "neck": id}
    equipped_toys_json: Mapped[list] = mapped_column(JSON, default=list)  # up to 2 toy ids

    user: Mapped[User] = relationship(back_populates="pet")


class PetInventory(Base):
    __tablename__ = "pet_inventory"
    __table_args__ = (UniqueConstraint("user_id", "item_id", name="uq_pet_inventory_item"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    item_id: Mapped[str] = mapped_column(String(64), nullable=False)
    item_type: Mapped[str] = mapped_column(String(16), nullable=False)  # accessory | toy
    purchased_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    __table_args__ = (UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    achievement_id: Mapped[str] = mapped_column(String(64), nullable=False)
    unlocked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class RewardLedger(Base):
    __tablename__ = "reward_ledger"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    event_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    oranges_delta: Mapped[int] = mapped_column(Integer, default=0)
    reason: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SubscriptionPurchase(Base):
    """Immutable ledger of REAL paid Telegram Stars purchases (strictly excludes free gifts)."""

    __tablename__ = "subscription_purchases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    plan: Mapped[str] = mapped_column(String(32), default="premium_30d")
    stars_amount: Mapped[int] = mapped_column(Integer, default=50)
    duration_days: Mapped[int] = mapped_column(Integer, default=30)
    telegram_payment_charge_id: Mapped[str | None] = mapped_column(String(256), unique=True, nullable=True)
    is_sandbox: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class SubscriptionGift(Base):
    """Extensible subscription gifting ledger (admin gifts today, user-to-user gifts in future)."""

    __tablename__ = "subscription_gifts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sender_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    sender_telegram_id: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False)
    sender_username: Mapped[str | None] = mapped_column(String(128), nullable=True)
    sender_display_name: Mapped[str] = mapped_column(String(128), default="Scrollify")

    recipient_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    recipient_telegram_id: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False)

    days: Mapped[int] = mapped_column(Integer, nullable=False)
    gift_type: Mapped[str] = mapped_column(String(24), default="admin_gift")  # admin_gift | user_gift
    stars_paid_by_sender: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str | None] = mapped_column(String(240), nullable=True)

    applied_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class LessonProgress(Base):
    """Per-user structured lesson progress with exact mid-lesson step resume & verification stats."""

    __tablename__ = "lesson_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "topic_id", "lesson_id", name="uq_lesson_prog_user_dir_top_les"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    lesson_id: Mapped[str] = mapped_column(String(96), index=True, nullable=False)

    status: Mapped[str] = mapped_column(String(24), default="in_progress")  # in_progress | completed
    current_step_index: Mapped[int] = mapped_column(Integer, default=0)
    saved_results_json: Mapped[list] = mapped_column(JSON, default=list)
    active_steps_json: Mapped[list] = mapped_column(JSON, default=list)

    best_accuracy: Mapped[int] = mapped_column(Integer, default=0)
    last_accuracy: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    oranges_earned_total: Mapped[int] = mapped_column(Integer, default=0)

    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class UserWordMastery(Base):
    """Spaced-repetition (SM-2) word mastery record per user & learning direction."""

    __tablename__ = "user_word_mastery"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "word_key", name="uq_word_mastery_user_dir_key"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    word_key: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    word_text: Mapped[str] = mapped_column(String(128), default="")
    translation: Mapped[str] = mapped_column(String(160), default="")

    mastery_score: Mapped[int] = mapped_column(Integer, default=20)  # 0..100
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    streak: Mapped[int] = mapped_column(Integer, default=0)
    ease_x100: Mapped[int] = mapped_column(Integer, default=250)  # SM-2 ease * 100
    interval_hours: Mapped[int] = mapped_column(Integer, default=4)
    contexts_json: Mapped[list] = mapped_column(JSON, default=list)  # distinct exercise formats passed!

    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UserGrammarMastery(Base):
    """Per-user grammar rule mastery & spaced-repetition schedule."""

    __tablename__ = "user_grammar_mastery"
    __table_args__ = (
        UniqueConstraint("user_id", "direction", "rule_id", name="uq_grammar_mastery_user_dir_rule"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    rule_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    rule_title: Mapped[str] = mapped_column(String(160), default="")

    mastery_score: Mapped[int] = mapped_column(Integer, default=25)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    streak: Mapped[int] = mapped_column(Integer, default=0)
    interval_hours: Mapped[int] = mapped_column(Integer, default=8)

    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class LearningMistake(Base):
    """Tracks concrete user mistakes so adaptive practice & review reinforce weak items."""

    __tablename__ = "learning_mistakes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    direction: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    topic_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    lesson_id: Mapped[str] = mapped_column(String(96), index=True, nullable=False)
    step_id: Mapped[str] = mapped_column(String(96), default="")

    item_type: Mapped[str] = mapped_column(String(24), default="word")  # word | grammar | exercise
    item_key: Mapped[str] = mapped_column(String(96), index=True, default="")
    prompt: Mapped[str] = mapped_column(Text, default="")
    user_answer: Mapped[str] = mapped_column(Text, default="")
    expected_answer: Mapped[str] = mapped_column(Text, default="")
    explanation: Mapped[str] = mapped_column(Text, default="")

    resolved: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

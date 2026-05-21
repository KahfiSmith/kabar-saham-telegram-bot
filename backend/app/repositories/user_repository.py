from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.telegram_user import TelegramUser
from app.schemas.telegram_user import TelegramUserPreferenceUpdate


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[TelegramUser]:
        return list(self.db.scalars(select(TelegramUser).order_by(TelegramUser.joined_at.desc())).all())

    def list_active(self) -> list[TelegramUser]:
        return list(
            self.db.scalars(
                select(TelegramUser)
                .where(TelegramUser.status == "active")
                .order_by(TelegramUser.joined_at.asc())
            ).all()
        )

    def get_by_telegram_user_id(self, telegram_user_id: int) -> TelegramUser | None:
        return self.db.scalar(select(TelegramUser).where(TelegramUser.telegram_user_id == telegram_user_id).limit(1))

    def get(self, user_id: int) -> TelegramUser | None:
        return self.db.get(TelegramUser, user_id)

    def upsert_active_user(
        self,
        telegram_user_id: int,
        username: str | None = None,
        first_name: str | None = None,
    ) -> TelegramUser:
        user = self.get_by_telegram_user_id(telegram_user_id)
        now = datetime.now(UTC)

        if user is None:
            user = TelegramUser(
                telegram_user_id=telegram_user_id,
                username=username,
                first_name=first_name,
                joined_at=now,
                last_active_at=now,
                status="active",
                quiet_start_hour=21,
                quiet_end_hour=7,
                max_news_per_day=10,
            )
            self.db.add(user)
        else:
            user.username = username
            user.first_name = first_name
            user.last_active_at = now
            user.status = "active"

        self.db.flush()
        return user

    def mark_inactive(self, telegram_user_id: int) -> TelegramUser | None:
        user = self.get_by_telegram_user_id(telegram_user_id)
        if user is None:
            return None

        user.status = "inactive"
        user.last_active_at = datetime.now(UTC)
        self.db.flush()
        return user

    def update_quiet_hours(self, telegram_user_id: int, quiet_start_hour: int, quiet_end_hour: int) -> TelegramUser | None:
        user = self.get_by_telegram_user_id(telegram_user_id)
        if user is None:
            return None

        user.quiet_start_hour = quiet_start_hour
        user.quiet_end_hour = quiet_end_hour
        user.last_active_at = datetime.now(UTC)
        self.db.flush()
        return user

    def update_max_news_per_day(self, telegram_user_id: int, max_news_per_day: int) -> TelegramUser | None:
        user = self.get_by_telegram_user_id(telegram_user_id)
        if user is None:
            return None

        user.max_news_per_day = max_news_per_day
        user.last_active_at = datetime.now(UTC)
        self.db.flush()
        return user

    def update_preferences(self, user_id: int, payload: TelegramUserPreferenceUpdate) -> TelegramUser | None:
        user = self.get(user_id)
        if user is None:
            return None

        user.quiet_start_hour = payload.quiet_start_hour
        user.quiet_end_hour = payload.quiet_end_hour
        user.max_news_per_day = payload.max_news_per_day
        user.last_active_at = datetime.now(UTC)
        self.db.flush()
        return user

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(TelegramUser)) or 0

    def count_joined_since(self, since: datetime) -> int:
        return self.db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.joined_at >= since)) or 0

    def count_by_status(self, status: str) -> int:
        return self.db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.status == status)) or 0

    def get_stats(self) -> dict[str, int]:
        now = datetime.now(UTC)
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return {
            "total_users": self.count(),
            "new_users_today": self.count_joined_since(today),
            "new_users_7_days": self.count_joined_since(now - timedelta(days=7)),
            "active_users": self.count_by_status("active"),
            "idle_users": self.count_by_status("idle"),
            "inactive_users": self.count_by_status("inactive"),
        }

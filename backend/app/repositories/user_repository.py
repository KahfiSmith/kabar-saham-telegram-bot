from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.telegram_user import TelegramUser


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[TelegramUser]:
        return list(self.db.scalars(select(TelegramUser).order_by(TelegramUser.joined_at.desc())).all())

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

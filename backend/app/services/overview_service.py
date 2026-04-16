from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.article import Article
from app.models.error_log import ErrorLog
from app.repositories.article_repository import ArticleRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.error_repository import ErrorRepository
from app.repositories.user_repository import UserRepository


class OverviewService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.articles = ArticleRepository(db)
        self.deliveries = DeliveryRepository(db)
        self.errors = ErrorRepository(db)

    def get_overview(self) -> dict:
        today = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        user_stats = self.users.get_stats()
        news_today = self.db.scalar(
            select(func.count()).select_from(Article).where(Article.collected_at >= today)
        ) or 0
        errors_today = self.db.scalar(
            select(func.count()).select_from(ErrorLog).where(ErrorLog.created_at >= today)
        ) or 0

        return {
            **user_stats,
            "news_today": news_today,
            "sent_today": self.deliveries.count_sent_since(today),
            "errors_today": errors_today,
            "recent_news": self.articles.list(limit=5),
            "recent_errors": self.errors.list(limit=5),
        }

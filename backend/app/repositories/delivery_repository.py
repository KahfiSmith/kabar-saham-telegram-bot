from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.article import Article
from app.models.delivery import Delivery


class DeliveryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def count_sent_since(self, since: datetime) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(Delivery)
                .where(Delivery.status == "sent", Delivery.sent_at >= since)
            )
            or 0
        )

    def count_sent_to_target_since(self, target_id: str, since: datetime) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(Delivery)
                .where(
                    Delivery.status == "sent",
                    Delivery.target_id == target_id,
                    Delivery.sent_at >= since,
                )
            )
            or 0
        )

    def has_sent_to_target(self, article_id: int, target_id: str) -> bool:
        return (
            self.db.scalar(
                select(Delivery.id)
                .where(
                    Delivery.article_id == article_id,
                    Delivery.target_id == target_id,
                    Delivery.status == "sent",
                )
                .limit(1)
            )
            is not None
        )

    def create_attempt(self, article: Article, target_type: str, target_id: str) -> Delivery:
        delivery = Delivery(
            article_id=article.id,
            target_type=target_type,
            target_id=target_id,
            status="pending",
        )
        self.db.add(delivery)
        self.db.flush()
        return delivery

    def mark_sent(self, delivery: Delivery) -> Delivery:
        delivery.status = "sent"
        delivery.sent_at = datetime.now(UTC)
        delivery.error_message = None
        self.db.flush()
        return delivery

    def mark_failed(self, delivery: Delivery, error_message: str) -> Delivery:
        delivery.status = "failed"
        delivery.error_message = error_message[:2000]
        self.db.flush()
        return delivery

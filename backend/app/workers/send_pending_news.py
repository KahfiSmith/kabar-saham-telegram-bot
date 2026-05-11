import asyncio
from argparse import ArgumentParser
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.article import Article
from app.models.telegram_user import TelegramUser
from app.repositories.article_repository import ArticleRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.error_repository import ErrorRepository
from app.repositories.user_repository import UserRepository
from app.services.telegram_service import TelegramService

MessageSender = Callable[[str, str], Awaitable[None]]


def _telegram_configured() -> bool:
    token = settings.telegram_bot_token.strip()
    return bool(token and not token.startswith("your_"))


def format_article_message(article: Article) -> str:
    return f"{article.title}\n\n{article.url}"


def _is_quiet_hour(now_hour: int, quiet_start_hour: int, quiet_end_hour: int) -> bool:
    if quiet_start_hour == quiet_end_hour:
        return False
    if quiet_start_hour < quiet_end_hour:
        return quiet_start_hour <= now_hour < quiet_end_hour
    return now_hour >= quiet_start_hour or now_hour < quiet_end_hour


def _start_of_today_jakarta() -> datetime:
    now = datetime.now(ZoneInfo("Asia/Jakarta"))
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def _user_can_receive_news(
    user: TelegramUser,
    article: Article,
    delivery_repository: DeliveryRepository,
    now_hour: int,
    today_start: datetime,
) -> bool:
    target_id = str(user.telegram_user_id)
    if _is_quiet_hour(now_hour, user.quiet_start_hour, user.quiet_end_hour):
        return False
    if delivery_repository.has_sent_to_target(article.id, target_id):
        return False
    return delivery_repository.count_sent_to_target_since(target_id, today_start) < user.max_news_per_day


def _all_active_users_received(
    article: Article,
    active_users: list[TelegramUser],
    delivery_repository: DeliveryRepository,
) -> bool:
    return bool(active_users) and all(
        delivery_repository.has_sent_to_target(article.id, str(user.telegram_user_id)) for user in active_users
    )


async def _default_sender(text: str, chat_id: str) -> None:
    service = TelegramService()
    await service.send_message(text=text, chat_id=chat_id)


async def send_pending_articles(
    db: Session,
    sender: MessageSender | None = None,
    chat_id: str | None = None,
    limit: int | None = None,
) -> dict[str, int]:
    article_repository = ArticleRepository(db)
    delivery_repository = DeliveryRepository(db)
    error_repository = ErrorRepository(db)
    user_repository = UserRepository(db)
    active_users = user_repository.list_active()
    explicit_chat_ids = [chat_id] if chat_id is not None else []
    today_start = _start_of_today_jakarta()
    now_hour = datetime.now(ZoneInfo("Asia/Jakarta")).hour
    published_after = datetime.now(UTC) - timedelta(hours=24)
    stale_skipped = article_repository.skip_stale_pending(published_after)
    pending_articles = article_repository.list_pending(limit=limit, published_after=published_after)

    result = {
        "pending": len(pending_articles),
        "sent": 0,
        "failed": 0,
        "skipped": stale_skipped,
    }

    if not pending_articles:
        return result

    if not explicit_chat_ids and not active_users:
        result["skipped"] += len(pending_articles)
        return result

    if sender is None and not _telegram_configured():
        error_repository.create(
            module="send_pending_news",
            error_message="Telegram bot token or chat id is not configured",
            detail="Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in backend/.env",
        )
        db.commit()
        result["skipped"] += len(pending_articles)
        return result

    sender = sender or _default_sender

    for article in pending_articles:
        target_chat_ids = explicit_chat_ids or [
            str(user.telegram_user_id)
            for user in active_users
            if _user_can_receive_news(user, article, delivery_repository, now_hour, today_start)
        ]
        if not target_chat_ids:
            if _all_active_users_received(article, active_users, delivery_repository):
                article_repository.mark_status(article, "sent")
                db.commit()
            result["skipped"] += 1
            continue

        article_sent = 0
        for target_chat_id in target_chat_ids:
            delivery = delivery_repository.create_attempt(
                article=article,
                target_type="telegram_chat",
                target_id=target_chat_id,
            )
            try:
                await sender(format_article_message(article), target_chat_id)
            except Exception as exc:  # noqa: BLE001 - keep processing remaining active users.
                delivery_repository.mark_failed(delivery, str(exc))
                error_repository.create(
                    module="send_pending_news",
                    error_message=str(exc),
                    detail=f"article_id={article.id} target_chat_id={target_chat_id}",
                )
                result["failed"] += 1
            else:
                delivery_repository.mark_sent(delivery)
                article_sent += 1
                result["sent"] += 1

        if explicit_chat_ids and article_sent:
            article_repository.mark_status(article, "sent")
        elif explicit_chat_ids and not article_sent:
            article_repository.mark_status(article, "failed")
        elif _all_active_users_received(article, active_users, delivery_repository):
            article_repository.mark_status(article, "sent")

        db.commit()

    return result


def main() -> None:
    parser = ArgumentParser(description="Send pending news articles to Telegram.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum pending articles to send.")
    args = parser.parse_args()

    with SessionLocal() as db:
        result = asyncio.run(send_pending_articles(db, limit=args.limit))
    print(
        "Send pending news complete: "
        f"pending={result['pending']} sent={result['sent']} "
        f"failed={result['failed']} skipped={result['skipped']}"
    )


if __name__ == "__main__":
    main()

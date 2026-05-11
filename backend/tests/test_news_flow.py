import asyncio
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select, create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.collectors.base import BaseCollector, CollectedArticle
from app.core.config import settings
from app.core.database import Base
from app.models import Article, Delivery, ErrorLog, Source
from app.repositories.user_repository import UserRepository
from app.workers.fetch_news import fetch_news_from_sources
from app.workers.send_pending_news import send_pending_articles


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        yield db


class StaticCollector(BaseCollector):
    def collect(self) -> list[CollectedArticle]:
        return [
            CollectedArticle(
                title="IHSG menguat, saham BBCA ikut naik",
                url="https://example.com/first",
                source="Example RSS",
                published_at=datetime(2026, 4, 16, tzinfo=UTC),
                summary="First summary",
            ),
            CollectedArticle(
                title="Duplicate saham article",
                url="https://example.com/first",
                source="Example RSS",
            ),
            CollectedArticle(
                title="Harga minyak dunia turun",
                url="https://example.com/not-stock",
                source="Example RSS",
            ),
        ]


class FailingCollector(BaseCollector):
    def collect(self) -> list[CollectedArticle]:
        raise RuntimeError("feed unavailable")


def add_source(db_session, name: str = "Example RSS") -> Source:
    source = Source(
        name=name,
        type="rss",
        url="https://example.com/feed.xml",
        is_active=True,
        status="active",
    )
    db_session.add(source)
    db_session.commit()
    return source


def test_fetch_news_stores_articles_and_dedupes_by_url(db_session):
    add_source(db_session)

    first_result = fetch_news_from_sources(db_session, collector_factory=lambda source: StaticCollector())
    second_result = fetch_news_from_sources(db_session, collector_factory=lambda source: StaticCollector())

    articles = list(db_session.scalars(select(Article)).all())

    assert first_result["inserted"] == 1
    assert first_result["duplicates"] == 1
    assert first_result["filtered"] == 1
    assert second_result["inserted"] == 0
    assert second_result["duplicates"] == 2
    assert second_result["filtered"] == 1
    assert len(articles) == 1
    assert articles[0].url == "https://example.com/first"
    assert articles[0].status == "pending"


def test_fetch_news_logs_source_errors(db_session):
    source = add_source(db_session)

    result = fetch_news_from_sources(db_session, collector_factory=lambda source: FailingCollector())

    db_session.refresh(source)
    errors = list(db_session.scalars(select(ErrorLog)).all())

    assert result["errors"] == 1
    assert source.status == "error"
    assert len(errors) == 1
    assert errors[0].module == "fetch_news"
    assert "feed unavailable" in errors[0].error_message


def test_send_pending_articles_sends_to_telegram_and_records_delivery(db_session):
    article = Article(
        title="Market update",
        url="https://example.com/market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="pending",
    )
    db_session.add(article)
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender, chat_id="12345"))

    db_session.refresh(article)
    deliveries = list(db_session.scalars(select(Delivery)).all())

    assert result == {"pending": 1, "sent": 1, "failed": 0, "skipped": 0}
    assert article.status == "sent"
    assert len(deliveries) == 1
    assert deliveries[0].status == "sent"
    assert sent_messages == [("Market update\n\nhttps://example.com/market-update", "12345")]


def test_send_pending_articles_broadcasts_to_active_users_only(db_session):
    article = Article(
        title="Market update",
        url="https://example.com/broadcast-market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="pending",
    )
    db_session.add(article)
    user_repository = UserRepository(db_session)
    user_repository.upsert_active_user(telegram_user_id=123, username="active1")
    user_repository.upsert_active_user(telegram_user_id=456, username="active2")
    inactive_user = user_repository.upsert_active_user(telegram_user_id=789, username="inactive")
    inactive_user.status = "inactive"
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender))

    db_session.refresh(article)
    deliveries = list(db_session.scalars(select(Delivery)).all())

    assert result == {"pending": 1, "sent": 2, "failed": 0, "skipped": 0}
    assert article.status == "sent"
    assert [delivery.target_id for delivery in deliveries] == ["123", "456"]
    assert sent_messages == [
        ("Market update\n\nhttps://example.com/broadcast-market-update", "123"),
        ("Market update\n\nhttps://example.com/broadcast-market-update", "456"),
    ]


def test_send_pending_articles_respects_user_quiet_hours(db_session):
    article = Article(
        title="Market update",
        url="https://example.com/quiet-market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="pending",
    )
    db_session.add(article)
    current_hour = datetime.now(ZoneInfo("Asia/Jakarta")).hour
    user = UserRepository(db_session).upsert_active_user(telegram_user_id=123, username="quiet")
    user.quiet_start_hour = current_hour
    user.quiet_end_hour = (current_hour + 1) % 24
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender))

    db_session.refresh(article)

    assert result == {"pending": 1, "sent": 0, "failed": 0, "skipped": 1}
    assert article.status == "pending"
    assert sent_messages == []


def test_send_pending_articles_respects_user_daily_limit(db_session):
    article = Article(
        title="Market update",
        url="https://example.com/limited-market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="pending",
    )
    previous_article = Article(
        title="Previous market update",
        url="https://example.com/previous-market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="sent",
    )
    db_session.add_all([article, previous_article])
    user = UserRepository(db_session).upsert_active_user(telegram_user_id=123, username="limited")
    user.max_news_per_day = 1
    db_session.flush()
    db_session.add(
        Delivery(
            article_id=previous_article.id,
            target_type="telegram_chat",
            target_id="123",
            status="sent",
            sent_at=datetime.now(UTC),
        )
    )
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender))

    db_session.refresh(article)

    assert result == {"pending": 1, "sent": 0, "failed": 0, "skipped": 1}
    assert article.status == "pending"
    assert sent_messages == []


def test_send_pending_articles_logs_missing_telegram_config(db_session, monkeypatch):
    monkeypatch.setattr(settings, "telegram_bot_token", "your_telegram_bot_token")
    monkeypatch.setattr(settings, "telegram_chat_id", "your_test_chat_id")
    article = Article(
        title="Market update",
        url="https://example.com/market-update",
        source="Example RSS",
        published_at=datetime.now(UTC),
        status="pending",
    )
    db_session.add(article)
    UserRepository(db_session).upsert_active_user(telegram_user_id=123, username="active")
    db_session.commit()

    result = asyncio.run(send_pending_articles(db_session))

    db_session.refresh(article)
    errors = list(db_session.scalars(select(ErrorLog)).all())
    deliveries = list(db_session.scalars(select(Delivery)).all())

    assert result == {"pending": 1, "sent": 0, "failed": 0, "skipped": 1}
    assert article.status == "pending"
    assert deliveries == []
    assert len(errors) == 1
    assert errors[0].module == "send_pending_news"


def test_send_pending_articles_only_sends_recent_articles_newest_first(db_session):
    now = datetime.now(UTC)
    stale_article = Article(
        title="Old market update",
        url="https://example.com/old-market-update",
        source="Example RSS",
        published_at=now - timedelta(hours=25),
        status="pending",
    )
    older_recent_article = Article(
        title="Older recent market update",
        url="https://example.com/older-recent-market-update",
        source="Example RSS",
        published_at=now - timedelta(hours=2),
        status="pending",
    )
    newest_article = Article(
        title="Newest market update",
        url="https://example.com/newest-market-update",
        source="Example RSS",
        published_at=now - timedelta(minutes=10),
        status="pending",
    )
    db_session.add_all([stale_article, older_recent_article, newest_article])
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender, chat_id="12345", limit=1))

    db_session.refresh(stale_article)
    db_session.refresh(older_recent_article)
    db_session.refresh(newest_article)

    assert result == {"pending": 1, "sent": 1, "failed": 0, "skipped": 1}
    assert stale_article.status == "skipped"
    assert older_recent_article.status == "pending"
    assert newest_article.status == "sent"
    assert sent_messages == [("Newest market update\n\nhttps://example.com/newest-market-update", "12345")]


def test_send_pending_articles_uses_collected_at_when_published_at_is_missing(db_session):
    now = datetime.now(UTC)
    stale_scraped_article = Article(
        title="Old scraped market update",
        url="https://example.com/old-scraped-market-update",
        source="Investor.id",
        collected_at=now - timedelta(hours=25),
        status="pending",
    )
    recent_scraped_article = Article(
        title="Recent scraped market update",
        url="https://example.com/recent-scraped-market-update",
        source="Indo Premier Sekuritas",
        collected_at=now - timedelta(minutes=10),
        status="pending",
    )
    db_session.add_all([stale_scraped_article, recent_scraped_article])
    db_session.commit()
    sent_messages: list[tuple[str, str]] = []

    async def fake_sender(text: str, chat_id: str) -> None:
        sent_messages.append((text, chat_id))

    result = asyncio.run(send_pending_articles(db_session, sender=fake_sender, chat_id="12345", limit=5))

    db_session.refresh(stale_scraped_article)
    db_session.refresh(recent_scraped_article)

    assert result == {"pending": 1, "sent": 1, "failed": 0, "skipped": 1}
    assert stale_scraped_article.status == "skipped"
    assert recent_scraped_article.status == "sent"
    assert sent_messages == [("Recent scraped market update\n\nhttps://example.com/recent-scraped-market-update", "12345")]


def test_article_repository_deletes_old_collected_articles(db_session):
    now = datetime.now(UTC)
    old_article = Article(
        title="Old market update",
        url="https://example.com/old-collected-market-update",
        source="Example RSS",
        collected_at=now - timedelta(days=8),
        status="sent",
    )
    recent_article = Article(
        title="Recent market update",
        url="https://example.com/recent-collected-market-update",
        source="Example RSS",
        collected_at=now - timedelta(days=2),
        status="sent",
    )
    db_session.add_all([old_article, recent_article])
    db_session.commit()

    from app.repositories.article_repository import ArticleRepository

    deleted = ArticleRepository(db_session).delete_collected_before(now - timedelta(days=7))
    db_session.commit()

    remaining_urls = {article.url for article in db_session.scalars(select(Article)).all()}

    assert deleted == 1
    assert remaining_urls == {"https://example.com/recent-collected-market-update"}


def test_rss_collector_removes_image_html_from_summary(monkeypatch):
    from app.collectors.rss_collector import RSSCollector

    class FakeFeed:
        bozo = False
        entries = [
            {
                "title": "IHSG naik",
                "link": "https://example.com/ihsg",
                "summary": '<img src="https://example.com/image.jpg">Saham bank menguat',
            }
        ]

    monkeypatch.setattr("app.collectors.rss_collector.feedparser.parse", lambda url: FakeFeed())

    articles = RSSCollector("Example RSS", "https://example.com/feed.xml").collect()

    assert articles[0].summary == "Saham bank menguat"
    assert "img" not in articles[0].summary

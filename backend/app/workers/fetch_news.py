from collections.abc import Callable
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.collectors.base import BaseCollector
from app.collectors.rss_collector import RSSCollector
from app.collectors.scraper_collector import ScraperCollector
from app.core.database import SessionLocal
from app.models.source import Source
from app.repositories.article_repository import ArticleRepository
from app.repositories.error_repository import ErrorRepository
from app.repositories.source_repository import SourceRepository
from app.services.news_filter_service import is_stock_related

CollectorFactory = Callable[[Source], BaseCollector]


def _default_collector_factory(source: Source) -> BaseCollector:
    if source.type == "scraper":
        return ScraperCollector(source.name, source.url)
    return RSSCollector(source.name, source.url)


def fetch_news_from_sources(
    db: Session,
    collector_factory: CollectorFactory | None = None,
) -> dict[str, int]:
    source_repository = SourceRepository(db)
    article_repository = ArticleRepository(db)
    error_repository = ErrorRepository(db)
    collector_factory = collector_factory or _default_collector_factory

    result = {
        "sources": 0,
        "collected": 0,
        "filtered": 0,
        "inserted": 0,
        "duplicates": 0,
        "errors": 0,
    }

    for source in source_repository.list_active_collectable():
        result["sources"] += 1
        source_id = source.id
        source_name = source.name
        source_url = source.url

        try:
            collector = collector_factory(source)
            collected_articles = collector.collect()
            result["collected"] += len(collected_articles)

            for article in collected_articles:
                if not is_stock_related(article):
                    result["filtered"] += 1
                    continue
                if article_repository.exists_by_url(article.url):
                    result["duplicates"] += 1
                    continue
                article_repository.create_from_collected(article)
                result["inserted"] += 1

            source_repository.mark_checked(source, datetime.now(UTC), "active")
            db.commit()
        except Exception as exc:  # noqa: BLE001 - workers should record operational failures and continue.
            db.rollback()
            fresh_source = db.get(Source, source_id)
            if fresh_source is not None:
                source_repository.mark_checked(fresh_source, datetime.now(UTC), "error")
            error_repository.create(
                module="fetch_news",
                error_message=str(exc),
                detail=f"source={source_name} url={source_url}",
            )
            db.commit()
            result["errors"] += 1

    return result


def main() -> None:
    with SessionLocal() as db:
        result = fetch_news_from_sources(db)
    print(
        "Fetch news complete: "
        f"sources={result['sources']} collected={result['collected']} "
        f"filtered={result['filtered']} inserted={result['inserted']} "
        f"duplicates={result['duplicates']} errors={result['errors']}"
    )


if __name__ == "__main__":
    main()

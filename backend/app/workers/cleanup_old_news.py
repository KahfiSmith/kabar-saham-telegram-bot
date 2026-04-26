from argparse import ArgumentParser
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.repositories.article_repository import ArticleRepository


def cleanup_old_articles(db: Session, retention_days: int | None = None) -> dict[str, int]:
    days = retention_days or settings.news_retention_days
    cutoff = datetime.now(UTC) - timedelta(days=days)
    deleted = ArticleRepository(db).delete_collected_before(cutoff)

    return {"retention_days": days, "deleted": deleted}


def main() -> None:
    parser = ArgumentParser(description="Delete stored news articles older than the retention window.")
    parser.add_argument("--retention-days", type=int, default=settings.news_retention_days)
    args = parser.parse_args()

    with SessionLocal() as db:
        result = cleanup_old_articles(db, retention_days=args.retention_days)
        db.commit()
    print(
        "Cleanup old news complete: "
        f"retention_days={result['retention_days']} deleted={result['deleted']}"
    )


if __name__ == "__main__":
    main()

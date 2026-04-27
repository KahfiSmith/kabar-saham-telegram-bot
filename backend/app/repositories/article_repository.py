from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.collectors.base import CollectedArticle
from app.models.article import Article


class ArticleRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, limit: int | None = None, offset: int = 0) -> list[Article]:
        statement = select(Article).order_by(Article.collected_at.desc())
        if offset:
            statement = statement.offset(offset)
        if limit is not None:
            statement = statement.limit(limit)
        return list(self.db.scalars(statement).all())

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Article)) or 0

    def get(self, article_id: int) -> Article:
        article = self.db.get(Article, article_id)
        if article is None:
            raise HTTPException(status_code=404, detail="Article not found")
        return article

    def exists_by_url(self, url: str) -> bool:
        return self.db.scalar(select(Article.id).where(Article.url == url).limit(1)) is not None

    def create_from_collected(self, article: CollectedArticle) -> Article:
        db_article = Article(
            title=article.title[:512],
            url=article.url,
            source=article.source,
            published_at=article.published_at,
            summary=article.summary,
            status="pending",
        )
        self.db.add(db_article)
        self.db.flush()
        return db_article

    def list_pending(self, limit: int | None = None, published_after: datetime | None = None) -> list[Article]:
        statement = select(Article).where(Article.status == "pending")
        if published_after is not None:
            effective_published_at = func.coalesce(Article.published_at, Article.collected_at)
            statement = statement.where(effective_published_at >= published_after)
            statement = statement.order_by(effective_published_at.desc(), Article.collected_at.desc())
        else:
            statement = statement.order_by(Article.collected_at.asc())
        if limit is not None:
            statement = statement.limit(limit)
        return list(self.db.scalars(statement).all())

    def skip_stale_pending(self, published_after: datetime) -> int:
        effective_published_at = func.coalesce(Article.published_at, Article.collected_at)
        result = self.db.execute(
            update(Article)
            .where(
                Article.status == "pending",
                effective_published_at < published_after,
            )
            .values(status="skipped")
        )
        return result.rowcount or 0

    def mark_status(self, article: Article, status: str) -> Article:
        article.status = status
        self.db.flush()
        return article

    def delete_collected_before(self, cutoff: datetime) -> int:
        result = self.db.execute(delete(Article).where(Article.collected_at < cutoff))
        return result.rowcount or 0

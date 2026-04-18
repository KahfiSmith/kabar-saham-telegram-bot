from sqlalchemy.orm import Session

from app.repositories.article_repository import ArticleRepository


class ArticleService:
    def __init__(self, db: Session) -> None:
        self.repository = ArticleRepository(db)

    def list_articles(self, limit: int | None = None, offset: int = 0):
        return self.repository.list(limit=limit, offset=offset)

    def list_articles_page(self, limit: int, offset: int) -> dict:
        return {
            "items": self.repository.list(limit=limit, offset=offset),
            "total": self.repository.count(),
            "limit": limit,
            "offset": offset,
        }

    def get_article(self, article_id: int):
        return self.repository.get(article_id)

from sqlalchemy.orm import Session

from app.repositories.article_repository import ArticleRepository


class ArticleService:
    def __init__(self, db: Session) -> None:
        self.repository = ArticleRepository(db)

    def list_articles(self):
        return self.repository.list()

    def get_article(self, article_id: int):
        return self.repository.get(article_id)

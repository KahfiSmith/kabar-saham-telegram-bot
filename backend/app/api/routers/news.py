from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.article import ArticleRead
from app.services.article_service import ArticleService

router = APIRouter(prefix="/news", tags=["news"])


@router.get("", response_model=list[ArticleRead])
async def list_news(db: Session = Depends(get_db)) -> list[ArticleRead]:
    return ArticleService(db).list_articles()


@router.get("/{article_id}", response_model=ArticleRead)
async def get_news(article_id: int, db: Session = Depends(get_db)) -> ArticleRead:
    return ArticleService(db).get_article(article_id)

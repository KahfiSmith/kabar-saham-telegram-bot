from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.article import ArticlePageRead, ArticleRead
from app.services.article_service import ArticleService

router = APIRouter(prefix="/news", tags=["news"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=ArticlePageRead)
async def list_news(
    limit: int = Query(default=15, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ArticlePageRead:
    return ArticleService(db).list_articles_page(limit=limit, offset=offset)


@router.get("/{article_id}", response_model=ArticleRead)
async def get_news(article_id: int, db: Session = Depends(get_db)) -> ArticleRead:
    return ArticleService(db).get_article(article_id)

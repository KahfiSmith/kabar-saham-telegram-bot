from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ArticleRead(BaseModel):
    id: int
    title: str
    url: HttpUrl
    source: str
    published_at: datetime | None
    collected_at: datetime
    summary: str | None
    status: str

    model_config = {"from_attributes": True}


class ArticlePageRead(BaseModel):
    items: list[ArticleRead]
    total: int
    limit: int
    offset: int

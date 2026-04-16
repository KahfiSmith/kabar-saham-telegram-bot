from pydantic import BaseModel

from app.schemas.article import ArticleRead
from app.schemas.error_log import ErrorLogRead


class OverviewRead(BaseModel):
    total_users: int
    new_users_today: int
    active_users: int
    idle_users: int
    inactive_users: int
    news_today: int
    sent_today: int
    errors_today: int
    recent_news: list[ArticleRead]
    recent_errors: list[ErrorLogRead]

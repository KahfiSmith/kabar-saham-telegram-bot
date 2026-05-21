from datetime import datetime

from pydantic import BaseModel, Field


class TelegramUserRead(BaseModel):
    id: int
    telegram_user_id: int
    username: str | None
    first_name: str | None
    joined_at: datetime
    last_active_at: datetime
    status: str
    quiet_start_hour: int
    quiet_end_hour: int
    max_news_per_day: int

    model_config = {"from_attributes": True}


class UserStatsRead(BaseModel):
    total_users: int
    new_users_today: int
    new_users_7_days: int
    active_users: int
    idle_users: int
    inactive_users: int


class TelegramUserPreferenceUpdate(BaseModel):
    quiet_start_hour: int = Field(ge=0, le=23)
    quiet_end_hour: int = Field(ge=0, le=23)
    max_news_per_day: int = Field(ge=1, le=720)

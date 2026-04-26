from datetime import datetime

from pydantic import BaseModel


class AnnouncementCreate(BaseModel):
    message: str
    type: str = "info"


class AnnouncementRead(BaseModel):
    id: int
    message: str
    type: str
    status: str
    created_at: datetime
    sent_at: datetime | None

    model_config = {"from_attributes": True}

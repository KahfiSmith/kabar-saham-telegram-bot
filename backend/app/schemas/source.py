from datetime import datetime

from pydantic import BaseModel, HttpUrl


class SourceCreate(BaseModel):
    name: str
    type: str
    url: HttpUrl
    is_active: bool = True


class SourceUpdate(BaseModel):
    name: str | None = None
    type: str | None = None
    url: HttpUrl | None = None
    is_active: bool | None = None
    status: str | None = None


class SourceRead(BaseModel):
    id: int
    name: str
    type: str
    url: HttpUrl
    is_active: bool
    last_checked_at: datetime | None
    status: str

    model_config = {"from_attributes": True}

from datetime import datetime

from pydantic import BaseModel


class ErrorLogRead(BaseModel):
    id: int
    module: str
    error_message: str
    detail: str | None
    created_at: datetime
    resolved: bool

    model_config = {"from_attributes": True}

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.error_log import ErrorLog


class ErrorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, limit: int | None = None) -> list[ErrorLog]:
        statement = select(ErrorLog).order_by(ErrorLog.created_at.desc())
        if limit is not None:
            statement = statement.limit(limit)
        return list(self.db.scalars(statement).all())

    def resolve(self, error_id: int) -> ErrorLog:
        error = self.db.get(ErrorLog, error_id)
        if error is None:
            raise HTTPException(status_code=404, detail="Error log not found")
        error.resolved = True
        self.db.commit()
        self.db.refresh(error)
        return error

    def create(self, module: str, error_message: str, detail: str | None = None) -> ErrorLog:
        error = ErrorLog(module=module, error_message=error_message, detail=detail)
        self.db.add(error)
        self.db.flush()
        return error

from sqlalchemy.orm import Session

from app.repositories.error_repository import ErrorRepository


class ErrorService:
    def __init__(self, db: Session) -> None:
        self.repository = ErrorRepository(db)

    def list_errors(self):
        return self.repository.list()

    def resolve_error(self, error_id: int):
        return self.repository.resolve(error_id)

from sqlalchemy.orm import Session

from app.repositories.source_repository import SourceRepository
from app.schemas.source import SourceCreate, SourceUpdate


class SourceService:
    def __init__(self, db: Session) -> None:
        self.repository = SourceRepository(db)

    def list_sources(self):
        return self.repository.list()

    def create_source(self, payload: SourceCreate):
        return self.repository.create(payload)

    def update_source(self, source_id: int, payload: SourceUpdate):
        return self.repository.update(source_id, payload)

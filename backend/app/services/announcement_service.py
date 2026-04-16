from sqlalchemy.orm import Session

from app.repositories.announcement_repository import AnnouncementRepository
from app.schemas.announcement import AnnouncementCreate


class AnnouncementService:
    def __init__(self, db: Session) -> None:
        self.repository = AnnouncementRepository(db)

    def list_announcements(self):
        return self.repository.list()

    def create_announcement(self, payload: AnnouncementCreate):
        return self.repository.create(payload)

    def mark_sent(self, announcement_id: int):
        return self.repository.mark_sent(announcement_id)

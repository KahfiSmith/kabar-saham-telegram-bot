from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.announcement import Announcement
from app.schemas.announcement import AnnouncementCreate


class AnnouncementRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Announcement]:
        return list(self.db.scalars(select(Announcement).order_by(Announcement.created_at.desc())).all())

    def create(self, payload: AnnouncementCreate) -> Announcement:
        announcement = Announcement(**payload.model_dump())
        self.db.add(announcement)
        self.db.commit()
        self.db.refresh(announcement)
        return announcement

    def get(self, announcement_id: int) -> Announcement:
        announcement = self.db.get(Announcement, announcement_id)
        if announcement is None:
            raise HTTPException(status_code=404, detail="Announcement not found")
        return announcement

    def mark_sent(self, announcement_id: int) -> Announcement:
        announcement = self.get(announcement_id)
        announcement.status = "sent"
        announcement.sent_at = datetime.now(UTC)
        self.db.commit()
        self.db.refresh(announcement)
        return announcement

    def mark_failed(self, announcement_id: int) -> Announcement:
        announcement = self.get(announcement_id)
        announcement.status = "failed"
        self.db.commit()
        self.db.refresh(announcement)
        return announcement

    def delete(self, announcement_id: int) -> None:
        announcement = self.get(announcement_id)
        self.db.delete(announcement)
        self.db.commit()

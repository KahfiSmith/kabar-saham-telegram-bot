from sqlalchemy.orm import Session

from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.error_repository import ErrorRepository
from app.schemas.announcement import AnnouncementCreate
from app.services.telegram_service import TelegramService


class AnnouncementService:
    def __init__(self, db: Session) -> None:
        self.repository = AnnouncementRepository(db)
        self.error_repository = ErrorRepository(db)

    def list_announcements(self):
        return self.repository.list()

    def create_announcement(self, payload: AnnouncementCreate):
        return self.repository.create(payload)

    def mark_sent(self, announcement_id: int):
        return self.repository.mark_sent(announcement_id)

    def delete_announcement(self, announcement_id: int) -> None:
        self.repository.delete(announcement_id)

    async def send_announcement(self, announcement_id: int):
        announcement = self.repository.get(announcement_id)
        text = announcement.message
        if announcement.type:
            text = f"[{announcement.type.upper()}] {text}"

        try:
            await TelegramService().send_message(text)
        except Exception as exc:  # noqa: BLE001 - record Telegram send failures for dashboard visibility.
            self.repository.mark_failed(announcement_id)
            self.error_repository.create(
                module="announcements",
                error_message=str(exc),
                detail=f"announcement_id={announcement_id}",
            )
            self.repository.db.commit()
            raise

        return self.repository.mark_sent(announcement_id)

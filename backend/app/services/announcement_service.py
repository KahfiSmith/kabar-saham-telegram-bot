from sqlalchemy.orm import Session

from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.error_repository import ErrorRepository
from app.repositories.user_repository import UserRepository
from app.schemas.announcement import AnnouncementCreate
from app.services.telegram_service import TelegramService


class AnnouncementService:
    def __init__(self, db: Session) -> None:
        self.repository = AnnouncementRepository(db)
        self.error_repository = ErrorRepository(db)
        self.user_repository = UserRepository(db)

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
            text = f"[{announcement.type.upper()}]\n\n{text}"

        active_users = self.user_repository.list_active()
        if not active_users:
            announcement = self.repository.mark_failed(announcement_id)
            self.error_repository.create(
                module="announcements",
                error_message="No active Telegram users",
                detail=f"announcement_id={announcement_id}",
            )
            self.repository.db.commit()
            return announcement

        sent = 0
        telegram_service = TelegramService()
        for user in active_users:
            try:
                await telegram_service.send_message(text=text, chat_id=str(user.telegram_user_id))
            except Exception as exc:  # noqa: BLE001 - keep broadcasting to remaining active users.
                self.error_repository.create(
                    module="announcements",
                    error_message=str(exc),
                    detail=f"announcement_id={announcement_id} target_chat_id={user.telegram_user_id}",
                )
            else:
                sent += 1

        if sent:
            return self.repository.mark_sent(announcement_id)

        announcement = self.repository.mark_failed(announcement_id)
        self.repository.db.commit()
        return announcement

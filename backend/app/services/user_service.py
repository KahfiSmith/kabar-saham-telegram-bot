from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.schemas.telegram_user import TelegramUserPreferenceUpdate


class UserService:
    def __init__(self, db: Session) -> None:
        self.repository = UserRepository(db)

    def list_users(self):
        return self.repository.list()

    def get_stats(self) -> dict[str, int]:
        return self.repository.get_stats()

    def update_preferences(self, user_id: int, payload: TelegramUserPreferenceUpdate):
        user = self.repository.update_preferences(user_id, payload)
        if user is None:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="User not found")
        self.repository.db.commit()
        self.repository.db.refresh(user)
        return user

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, db: Session) -> None:
        self.repository = UserRepository(db)

    def list_users(self):
        return self.repository.list()

    def get_stats(self) -> dict[str, int]:
        return self.repository.get_stats()

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models import Announcement, ErrorLog
from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.user_repository import UserRepository
from app.schemas.announcement import AnnouncementCreate
from app.services.announcement_service import AnnouncementService


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        yield db


def test_create_announcement_starts_as_draft(db_session) -> None:
    announcement = AnnouncementRepository(db_session).create(AnnouncementCreate(message="IHSG update", type="info"))

    assert announcement.status == "draft"
    assert announcement.sent_at is None


def test_delete_announcement_removes_row(db_session) -> None:
    announcement = AnnouncementRepository(db_session).create(AnnouncementCreate(message="IHSG update", type="info"))

    AnnouncementService(db_session).delete_announcement(announcement.id)

    assert db_session.get(Announcement, announcement.id) is None


@pytest.mark.asyncio
async def test_send_announcement_marks_sent(db_session, monkeypatch) -> None:
    announcement = AnnouncementRepository(db_session).create(AnnouncementCreate(message="IHSG update", type="info"))
    user_repository = UserRepository(db_session)
    user_repository.upsert_active_user(telegram_user_id=123, username="active1")
    user_repository.upsert_active_user(telegram_user_id=456, username="active2")
    inactive_user = user_repository.upsert_active_user(telegram_user_id=789, username="inactive")
    inactive_user.status = "inactive"
    db_session.commit()
    sent_messages: list[tuple[str, str | None]] = []

    class FakeTelegramService:
        async def send_message(self, text: str, chat_id: str | None = None) -> None:
            sent_messages.append((text, chat_id))

    monkeypatch.setattr("app.services.announcement_service.TelegramService", FakeTelegramService)

    result = await AnnouncementService(db_session).send_announcement(announcement.id)

    assert result.status == "sent"
    assert result.sent_at is not None
    assert sent_messages == [
        ("[INFO]\n\nIHSG update", "123"),
        ("[INFO]\n\nIHSG update", "456"),
    ]


@pytest.mark.asyncio
async def test_send_announcement_logs_failures(db_session, monkeypatch) -> None:
    announcement = AnnouncementRepository(db_session).create(AnnouncementCreate(message="IHSG update", type="info"))
    UserRepository(db_session).upsert_active_user(telegram_user_id=123, username="active")
    db_session.commit()

    class FailingTelegramService:
        async def send_message(self, text: str, chat_id: str | None = None) -> None:
            raise RuntimeError("telegram down")

    monkeypatch.setattr("app.services.announcement_service.TelegramService", FailingTelegramService)

    result = await AnnouncementService(db_session).send_announcement(announcement.id)

    db_session.refresh(announcement)
    errors = list(db_session.scalars(select(ErrorLog)).all())

    assert result.status == "failed"
    assert announcement.status == "failed"
    assert len(errors) == 1
    assert errors[0].module == "announcements"
    assert errors[0].error_message == "telegram down"

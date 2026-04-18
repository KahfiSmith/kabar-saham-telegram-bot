from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.repositories.user_repository import UserRepository
from app.workers.telegram_bot import BOT_COMMANDS, COMMAND_HELP_TEXT, WELCOME_TEXT


def test_welcome_message_lists_available_commands() -> None:
    assert "Selamat datang di Kabar Saham." in WELCOME_TEXT
    assert "/start" in WELCOME_TEXT
    assert "/help" in WELCOME_TEXT
    assert "/status" in WELCOME_TEXT
    assert "/stop" in WELCOME_TEXT
    assert COMMAND_HELP_TEXT in WELCOME_TEXT


def test_bot_commands_are_used_in_help_text() -> None:
    for command, description in BOT_COMMANDS:
        assert f"/{command} - {description}" in COMMAND_HELP_TEXT


def test_user_repository_upserts_active_user() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        repository = UserRepository(db)
        user = repository.upsert_active_user(telegram_user_id=123, username="kahfi", first_name="Kahfi")
        db.commit()

        assert user.status == "active"
        assert user.username == "kahfi"

        updated = repository.upsert_active_user(telegram_user_id=123, username="kahfismith", first_name="Kahfi")
        db.commit()

        assert updated.id == user.id
        assert updated.status == "active"
        assert updated.username == "kahfismith"


def test_user_repository_marks_user_inactive() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        repository = UserRepository(db)
        repository.upsert_active_user(telegram_user_id=123, username="kahfi", first_name="Kahfi")
        db.commit()

        user = repository.mark_inactive(telegram_user_id=123)
        db.commit()

        assert user is not None
        assert user.status == "inactive"

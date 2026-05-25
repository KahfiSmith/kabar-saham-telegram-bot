import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.repositories.user_repository import UserRepository
from app.services.telegram_webhook_service import handle_telegram_webhook_update
from app.workers.telegram_bot import BOT_COMMANDS, COMMAND_HELP_TEXT, WELCOME_TEXT


def test_welcome_message_lists_available_commands() -> None:
    assert "Selamat datang di Kabar Saham" in WELCOME_TEXT
    assert "bukan rekomendasi beli/jual" in WELCOME_TEXT
    assert "cek sumber asli" in WELCOME_TEXT
    assert "/start" in WELCOME_TEXT
    assert "/help" in WELCOME_TEXT
    assert "/status" in WELCOME_TEXT
    assert "/settings" in WELCOME_TEXT
    assert "/quiet" in WELCOME_TEXT
    assert "/limit" in WELCOME_TEXT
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
        assert user.quiet_start_hour == 21
        assert user.quiet_end_hour == 7
        assert user.max_news_per_day == 10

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


@pytest.mark.asyncio
async def test_telegram_webhook_start_saves_user_and_replies() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    sent_messages: list[tuple[int, str]] = []

    async def fake_sender(chat_id, text, reply_markup):
        sent_messages.append((chat_id, text))

    update = {
        "message": {
            "chat": {"id": 456},
            "from": {"username": "newuser", "first_name": "New"},
            "text": "/start",
        }
    }

    with Session() as db:
        handled = await handle_telegram_webhook_update(update, UserRepository(db), fake_sender)
        user = UserRepository(db).get_by_telegram_user_id(456)

    assert handled is True
    assert user is not None
    assert user.status == "active"
    assert user.username == "newuser"
    assert sent_messages == [(456, WELCOME_TEXT)]


@pytest.mark.asyncio
async def test_telegram_webhook_status_only_returns_subscription_status() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    sent_messages: list[tuple[int, str]] = []

    async def fake_sender(chat_id, text, reply_markup):
        sent_messages.append((chat_id, text))

    with Session() as db:
        repository = UserRepository(db)
        repository.upsert_active_user(telegram_user_id=456, username="newuser", first_name="New")
        db.commit()

        handled = await handle_telegram_webhook_update(
            {"message": {"chat": {"id": 456}, "from": {"username": "newuser"}, "text": "/status"}},
            repository,
            fake_sender,
        )

    assert handled is True
    assert sent_messages == [(456, "Status subscribe kamu: active")]


@pytest.mark.asyncio
async def test_telegram_webhook_settings_only_returns_notification_preferences() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    sent_messages: list[tuple[int, str]] = []

    async def fake_sender(chat_id, text, reply_markup):
        sent_messages.append((chat_id, text))

    with Session() as db:
        repository = UserRepository(db)
        repository.upsert_active_user(telegram_user_id=456, username="newuser", first_name="New")
        db.commit()

        handled = await handle_telegram_webhook_update(
            {"message": {"chat": {"id": 456}, "from": {"username": "newuser"}, "text": "/settings"}},
            repository,
            fake_sender,
        )

    assert handled is True
    assert "Status subscribe" not in sent_messages[0][1]
    assert "Quiet hours: 21:00-07:00 WIB" in sent_messages[0][1]
    assert "Limit berita harian: 10" in sent_messages[0][1]


@pytest.mark.asyncio
async def test_telegram_webhook_updates_quiet_hours_and_limit() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    sent_messages: list[tuple[int, str]] = []

    async def fake_sender(chat_id, text, reply_markup):
        sent_messages.append((chat_id, text))

    with Session() as db:
        repository = UserRepository(db)
        repository.upsert_active_user(telegram_user_id=456, username="newuser", first_name="New")
        db.commit()

        quiet_handled = await handle_telegram_webhook_update(
            {"message": {"chat": {"id": 456}, "from": {"username": "newuser"}, "text": "/quiet 22 6"}},
            repository,
            fake_sender,
        )
        limit_handled = await handle_telegram_webhook_update(
            {"message": {"chat": {"id": 456}, "from": {"username": "newuser"}, "text": "/limit 5"}},
            repository,
            fake_sender,
        )
        user = repository.get_by_telegram_user_id(456)

    assert quiet_handled is True
    assert limit_handled is True
    assert user is not None
    assert user.quiet_start_hour == 22
    assert user.quiet_end_hour == 6
    assert user.max_news_per_day == 5
    assert "Quiet hours: 22:00-06:00 WIB" in sent_messages[-2][1]
    assert "Limit berita harian: 5" in sent_messages[-1][1]

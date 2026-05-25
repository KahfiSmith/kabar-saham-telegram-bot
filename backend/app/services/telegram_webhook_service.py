from collections.abc import Awaitable, Callable
from typing import Any

from telegram import ReplyKeyboardMarkup

from app.repositories.user_repository import UserRepository
from app.workers.telegram_bot import (
    COMMAND_HELP_TEXT,
    COMMAND_KEYBOARD,
    WELCOME_TEXT,
    format_user_settings,
    format_user_status,
)

MessageSender = Callable[[int, str, ReplyKeyboardMarkup | None], Awaitable[None]]


def _get_message(update: dict[str, Any]) -> dict[str, Any] | None:
    message = update.get("message")
    return message if isinstance(message, dict) else None


def _get_command(text: str) -> str:
    command = text.strip().split(maxsplit=1)[0]
    return command.split("@", 1)[0].lower()


def _get_args(text: str) -> list[str]:
    parts = text.strip().split()
    return parts[1:]


def _parse_hour(value: str) -> int | None:
    if not value.isdigit():
        return None
    hour = int(value)
    return hour if 0 <= hour <= 23 else None


def _parse_limit(value: str) -> int | None:
    if not value.isdigit():
        return None
    limit = int(value)
    return limit if 1 <= limit <= 720 else None


async def handle_telegram_webhook_update(
    update: dict[str, Any],
    repository: UserRepository,
    send_message: MessageSender,
) -> bool:
    message = _get_message(update)
    if message is None:
        return False

    chat = message.get("chat")
    if not isinstance(chat, dict) or chat.get("id") is None:
        return False

    text = message.get("text")
    if not isinstance(text, str) or not text.startswith("/"):
        return False

    chat_id = int(chat["id"])
    from_user = message.get("from") if isinstance(message.get("from"), dict) else {}
    username = from_user.get("username")
    first_name = from_user.get("first_name")
    command = _get_command(text)
    args = _get_args(text)

    if command == "/start":
        repository.upsert_active_user(
            telegram_user_id=chat_id,
            username=username if isinstance(username, str) else None,
            first_name=first_name if isinstance(first_name, str) else None,
        )
        repository.db.commit()
        await send_message(chat_id, WELCOME_TEXT, COMMAND_KEYBOARD)
        return True

    if command == "/help":
        await send_message(chat_id, COMMAND_HELP_TEXT, COMMAND_KEYBOARD)
        return True

    if command == "/status":
        user = repository.get_by_telegram_user_id(chat_id)
        if user is None:
            await send_message(chat_id, "Kamu belum aktif. Ketik /start untuk mulai.", COMMAND_KEYBOARD)
        else:
            await send_message(chat_id, format_user_status(user), COMMAND_KEYBOARD)
        return True

    if command == "/settings":
        user = repository.get_by_telegram_user_id(chat_id)
        if user is None:
            await send_message(chat_id, "Kamu belum aktif. Ketik /start untuk mulai.", COMMAND_KEYBOARD)
        else:
            await send_message(chat_id, format_user_settings(user), COMMAND_KEYBOARD)
        return True

    if command == "/quiet":
        if len(args) != 2:
            await send_message(chat_id, "Format: /quiet 21 7", COMMAND_KEYBOARD)
            return True

        quiet_start_hour = _parse_hour(args[0])
        quiet_end_hour = _parse_hour(args[1])
        if quiet_start_hour is None or quiet_end_hour is None:
            await send_message(chat_id, "Jam harus angka 0 sampai 23. Contoh: /quiet 21 7", COMMAND_KEYBOARD)
            return True

        user = repository.update_quiet_hours(chat_id, quiet_start_hour, quiet_end_hour)
        repository.db.commit()
        if user is None:
            await send_message(chat_id, "Kamu belum aktif. Ketik /start untuk mulai.", COMMAND_KEYBOARD)
        else:
            await send_message(chat_id, format_user_settings(user), COMMAND_KEYBOARD)
        return True

    if command == "/limit":
        if len(args) != 1:
            await send_message(chat_id, "Format: /limit 10", COMMAND_KEYBOARD)
            return True

        max_news_per_day = _parse_limit(args[0])
        if max_news_per_day is None:
            await send_message(chat_id, "Limit harus angka 1 sampai 720. Contoh: /limit 10", COMMAND_KEYBOARD)
            return True

        user = repository.update_max_news_per_day(chat_id, max_news_per_day)
        repository.db.commit()
        if user is None:
            await send_message(chat_id, "Kamu belum aktif. Ketik /start untuk mulai.", COMMAND_KEYBOARD)
        else:
            await send_message(chat_id, format_user_settings(user), COMMAND_KEYBOARD)
        return True

    if command == "/stop":
        repository.mark_inactive(chat_id)
        repository.db.commit()
        await send_message(chat_id, "Subscribe dinonaktifkan. Ketik /start untuk aktif lagi.", COMMAND_KEYBOARD)
        return True

    await send_message(chat_id, "Command tidak dikenal. Ketik /help untuk melihat daftar command.", COMMAND_KEYBOARD)
    return True

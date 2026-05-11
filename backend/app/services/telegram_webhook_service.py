from collections.abc import Awaitable, Callable
from typing import Any

from telegram import ReplyKeyboardMarkup

from app.repositories.user_repository import UserRepository
from app.workers.telegram_bot import COMMAND_HELP_TEXT, COMMAND_KEYBOARD, WELCOME_TEXT

MessageSender = Callable[[int, str, ReplyKeyboardMarkup | None], Awaitable[None]]


def _get_message(update: dict[str, Any]) -> dict[str, Any] | None:
    message = update.get("message")
    return message if isinstance(message, dict) else None


def _get_command(text: str) -> str:
    command = text.strip().split(maxsplit=1)[0]
    return command.split("@", 1)[0].lower()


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
            await send_message(
                chat_id,
                (
                    f"Status kamu: {user.status}\n"
                    f"Quiet hours: {user.quiet_start_hour:02d}:00-{user.quiet_end_hour:02d}:00 WIB\n"
                    f"Limit berita harian: {user.max_news_per_day}"
                ),
                COMMAND_KEYBOARD,
            )
        return True

    if command == "/stop":
        repository.mark_inactive(chat_id)
        repository.db.commit()
        await send_message(chat_id, "Subscribe dinonaktifkan. Ketik /start untuk aktif lagi.", COMMAND_KEYBOARD)
        return True

    await send_message(chat_id, "Command tidak dikenal. Ketik /help untuk melihat daftar command.", COMMAND_KEYBOARD)
    return True

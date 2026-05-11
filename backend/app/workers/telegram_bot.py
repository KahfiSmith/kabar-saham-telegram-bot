import logging

from telegram import BotCommand, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app.core.config import settings
from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository

BOT_COMMANDS = [
    ("start", "Aktifkan bot"),
    ("help", "Lihat daftar command"),
    ("status", "Cek status subscribe"),
    ("stop", "Nonaktifkan subscribe"),
]

COMMAND_HELP_TEXT = "Command yang tersedia:\n" + "\n".join(
    f"/{command} - {description}" for command, description in BOT_COMMANDS
)
COMMAND_KEYBOARD = ReplyKeyboardMarkup(
    [["/status", "/help"], ["/stop"]],
    resize_keyboard=True,
)

WELCOME_TEXT = f"""Selamat datang di Kabar Saham

Bot ini digunakan untuk memantau berita saham dan pasar modal dari berbagai sumber publik agar informasi terbaru lebih mudah diikuti

Catatan penting:
- Informasi yang dikirim adalah berita dan pengumuman, bukan rekomendasi beli/jual
- Data bisa terlambat, berubah, atau tidak lengkap karena mengikuti sumber berita
- Selalu cek sumber asli sebelum mengambil keputusan investasi
- Kamu bisa nonaktifkan bot kapan saja dengan /stop

{COMMAND_HELP_TEXT}"""


def _telegram_configured() -> bool:
    token = settings.telegram_bot_token.strip()
    return bool(token and not token.startswith("your_"))


def _get_chat_id(update: Update) -> int | None:
    if update.effective_chat is None:
        return None
    return update.effective_chat.id


def _get_username(update: Update) -> str | None:
    if update.effective_user is None:
        return None
    return update.effective_user.username


def _get_first_name(update: Update) -> str | None:
    if update.effective_user is None:
        return None
    return update.effective_user.first_name


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    logging.info("Received /start from chat_id=%s username=%s", chat_id, _get_username(update))
    with SessionLocal() as db:
        UserRepository(db).upsert_active_user(
            telegram_user_id=chat_id,
            username=_get_username(update),
            first_name=_get_first_name(update),
        )
        db.commit()

    await update.effective_message.reply_text(WELCOME_TEXT, reply_markup=COMMAND_KEYBOARD)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return

    await update.effective_message.reply_text(COMMAND_HELP_TEXT, reply_markup=COMMAND_KEYBOARD)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    with SessionLocal() as db:
        user = UserRepository(db).get_by_telegram_user_id(chat_id)

    if user is None:
        await update.effective_message.reply_text("Kamu belum aktif. Ketik /start untuk mulai.", reply_markup=COMMAND_KEYBOARD)
        return

    await update.effective_message.reply_text(
        (
            f"Status kamu: {user.status}\n"
            f"Quiet hours: {user.quiet_start_hour:02d}:00-{user.quiet_end_hour:02d}:00 WIB\n"
            f"Limit berita harian: {user.max_news_per_day}"
        ),
        reply_markup=COMMAND_KEYBOARD,
    )


async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    with SessionLocal() as db:
        UserRepository(db).mark_inactive(chat_id)
        db.commit()

    await update.effective_message.reply_text(
        "Subscribe dinonaktifkan. Ketik /start untuk aktif lagi.",
        reply_markup=COMMAND_KEYBOARD,
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logging.exception("Telegram bot handler failed", exc_info=context.error)


async def set_bot_commands(application: Application) -> None:
    await application.bot.set_my_commands(
        [BotCommand(command=command, description=description) for command, description in BOT_COMMANDS]
    )


def build_application() -> Application:
    application = Application.builder().token(settings.telegram_bot_token).post_init(set_bot_commands).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_error_handler(error_handler)
    return application


def main() -> None:
    if not _telegram_configured():
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in backend/.env before running telegram bot worker")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    print("Telegram bot worker started. Press Ctrl+C to stop.")
    build_application().run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()

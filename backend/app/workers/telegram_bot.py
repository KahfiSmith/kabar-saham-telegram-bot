import logging

from telegram import BotCommand, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.telegram_user import TelegramUser
from app.repositories.user_repository import UserRepository

BOT_COMMANDS = [
    ("start", "Aktifkan bot"),
    ("help", "Lihat daftar command"),
    ("status", "Cek status subscribe"),
    ("settings", "Lihat pengaturan notifikasi"),
    ("quiet", "Atur jam senyap, contoh /quiet 21 7"),
    ("limit", "Atur batas berita harian, contoh /limit 10"),
    ("stop", "Nonaktifkan subscribe"),
]

COMMAND_HELP_TEXT = "Command yang tersedia:\n" + "\n".join(
    f"/{command} - {description}" for command, description in BOT_COMMANDS
)
COMMAND_KEYBOARD = ReplyKeyboardMarkup(
    [["/status", "/settings"], ["/help", "/stop"]],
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


def format_user_settings(user: TelegramUser) -> str:
    return (
        f"Quiet hours: {user.quiet_start_hour:02d}:00-{user.quiet_end_hour:02d}:00 WIB\n"
        f"Limit berita harian: {user.max_news_per_day}\n\n"
        "Ubah quiet hours:\n"
        "/quiet 21 7\n\n"
        "Ubah limit berita harian:\n"
        "/limit 10"
    )


def format_user_status(user: TelegramUser) -> str:
    status_label = "active" if user.status == "active" else "inactive"
    return f"Status subscribe kamu: {status_label}"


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

    await update.effective_message.reply_text(format_user_status(user), reply_markup=COMMAND_KEYBOARD)


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    with SessionLocal() as db:
        user = UserRepository(db).get_by_telegram_user_id(chat_id)

    if user is None:
        await update.effective_message.reply_text("Kamu belum aktif. Ketik /start untuk mulai.", reply_markup=COMMAND_KEYBOARD)
        return

    await update.effective_message.reply_text(format_user_settings(user), reply_markup=COMMAND_KEYBOARD)


async def quiet_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    if len(context.args) != 2:
        await update.effective_message.reply_text("Format: /quiet 21 7", reply_markup=COMMAND_KEYBOARD)
        return

    quiet_start_hour = _parse_hour(context.args[0])
    quiet_end_hour = _parse_hour(context.args[1])
    if quiet_start_hour is None or quiet_end_hour is None:
        await update.effective_message.reply_text("Jam harus angka 0 sampai 23. Contoh: /quiet 21 7", reply_markup=COMMAND_KEYBOARD)
        return

    with SessionLocal() as db:
        user = UserRepository(db).update_quiet_hours(chat_id, quiet_start_hour, quiet_end_hour)
        db.commit()

    if user is None:
        await update.effective_message.reply_text("Kamu belum aktif. Ketik /start untuk mulai.", reply_markup=COMMAND_KEYBOARD)
        return

    await update.effective_message.reply_text(format_user_settings(user), reply_markup=COMMAND_KEYBOARD)


async def limit_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    if len(context.args) != 1:
        await update.effective_message.reply_text("Format: /limit 10", reply_markup=COMMAND_KEYBOARD)
        return

    max_news_per_day = _parse_limit(context.args[0])
    if max_news_per_day is None:
        await update.effective_message.reply_text("Limit harus angka 1 sampai 720. Contoh: /limit 10", reply_markup=COMMAND_KEYBOARD)
        return

    with SessionLocal() as db:
        user = UserRepository(db).update_max_news_per_day(chat_id, max_news_per_day)
        db.commit()

    if user is None:
        await update.effective_message.reply_text("Kamu belum aktif. Ketik /start untuk mulai.", reply_markup=COMMAND_KEYBOARD)
        return

    await update.effective_message.reply_text(format_user_settings(user), reply_markup=COMMAND_KEYBOARD)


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
    application.add_handler(CommandHandler("settings", settings_command))
    application.add_handler(CommandHandler("quiet", quiet_command))
    application.add_handler(CommandHandler("limit", limit_command))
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

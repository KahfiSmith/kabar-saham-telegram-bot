from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app.core.config import settings
from app.core.database import SessionLocal
from app.repositories.article_repository import ArticleRepository
from app.repositories.user_repository import UserRepository
from app.workers.send_pending_news import format_article_message

COMMAND_HELP_TEXT = """Command yang tersedia:
/start - Aktifkan bot dan simpan user ke dashboard
/help - Lihat daftar command
/status - Cek status subscribe
/latest - Lihat 5 berita terbaru
/stop - Nonaktifkan subscribe"""

WELCOME_TEXT = f"""Selamat datang di Kabar Saham Bot.

Bot ini mengirim dan menampilkan berita saham terbaru.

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

    with SessionLocal() as db:
        UserRepository(db).upsert_active_user(
            telegram_user_id=chat_id,
            username=_get_username(update),
            first_name=_get_first_name(update),
        )
        db.commit()

    await update.effective_message.reply_text(WELCOME_TEXT)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return

    await update.effective_message.reply_text(COMMAND_HELP_TEXT)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    with SessionLocal() as db:
        user = UserRepository(db).get_by_telegram_user_id(chat_id)

    if user is None:
        await update.effective_message.reply_text("Kamu belum aktif. Ketik /start untuk mulai.")
        return

    await update.effective_message.reply_text(f"Status kamu: {user.status}")


async def latest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return

    with SessionLocal() as db:
        articles = ArticleRepository(db).list(limit=5)

    if not articles:
        await update.effective_message.reply_text("Belum ada berita tersimpan. Coba lagi setelah fetch news berjalan.")
        return

    messages = [format_article_message(article) for article in articles]
    await update.effective_message.reply_text("\n\n---\n\n".join(messages))


async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = _get_chat_id(update)
    if chat_id is None or update.effective_message is None:
        return

    with SessionLocal() as db:
        UserRepository(db).mark_inactive(chat_id)
        db.commit()

    await update.effective_message.reply_text("Subscribe dinonaktifkan. Ketik /start untuk aktif lagi.")


def build_application() -> Application:
    application = Application.builder().token(settings.telegram_bot_token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("latest", latest_command))
    application.add_handler(CommandHandler("stop", stop_command))
    return application


def main() -> None:
    if not _telegram_configured():
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in backend/.env before running telegram bot worker")

    print("Telegram bot worker started. Press Ctrl+C to stop.")
    build_application().run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

import asyncio

from telegram import Bot, BotCommand

from app.core.config import settings
from app.workers.telegram_bot import BOT_COMMANDS


def _build_webhook_url() -> str:
    if not settings.app_base_url:
        raise RuntimeError("Set APP_BASE_URL before registering Telegram webhook")
    if not settings.telegram_webhook_secret:
        raise RuntimeError("Set TELEGRAM_WEBHOOK_SECRET before registering Telegram webhook")

    app_base_url = settings.app_base_url.rstrip("/")
    return f"{app_base_url}{settings.api_v1_prefix}/telegram/webhook/{settings.telegram_webhook_secret}"


async def set_telegram_webhook() -> str:
    bot = Bot(settings.telegram_bot_token)
    webhook_url = _build_webhook_url()
    await bot.set_my_commands([BotCommand(command=command, description=description) for command, description in BOT_COMMANDS])
    await bot.set_webhook(url=webhook_url, allowed_updates=["message"], drop_pending_updates=True)
    return webhook_url


def main() -> None:
    webhook_url = asyncio.run(set_telegram_webhook())
    print(f"Telegram webhook registered: {webhook_url}")


if __name__ == "__main__":
    main()

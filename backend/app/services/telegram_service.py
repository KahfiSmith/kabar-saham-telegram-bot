from telegram import Bot

from app.core.config import settings


class TelegramService:
    def __init__(self) -> None:
        self.bot = Bot(settings.telegram_bot_token)

    async def send_message(self, text: str, chat_id: str | None = None) -> None:
        await self.bot.send_message(chat_id=chat_id or settings.telegram_chat_id, text=text)

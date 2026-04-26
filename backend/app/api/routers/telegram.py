from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from telegram import Bot, ReplyKeyboardMarkup

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import constant_time_equals
from app.repositories.user_repository import UserRepository
from app.services.telegram_webhook_service import handle_telegram_webhook_update

router = APIRouter(prefix="/telegram", tags=["telegram"])


async def _send_message(chat_id: int, text: str, reply_markup: ReplyKeyboardMarkup | None) -> None:
    await Bot(settings.telegram_bot_token).send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)


@router.post("/webhook/{secret}")
async def telegram_webhook(secret: str, update: dict[str, Any], db: Session = Depends(get_db)) -> dict[str, bool]:
    if not settings.telegram_webhook_secret or not constant_time_equals(secret, settings.telegram_webhook_secret):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid webhook secret")

    handled = await handle_telegram_webhook_update(update, UserRepository(db), _send_message)
    return {"ok": True, "handled": handled}

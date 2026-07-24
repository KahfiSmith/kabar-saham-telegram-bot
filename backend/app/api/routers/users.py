from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.telegram_user import TelegramUserRead, UserStatsRead, TelegramUserPreferenceUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=list[TelegramUserRead])
async def list_users(db: Session = Depends(get_db)) -> list[TelegramUserRead]:
    return UserService(db).list_users()


@router.get("/stats", response_model=UserStatsRead)
async def get_user_stats(db: Session = Depends(get_db)) -> UserStatsRead:
    return UserService(db).get_stats()


@router.patch("/{user_id}/preferences", response_model=TelegramUserRead)
async def update_user_preferences(
    user_id: int,
    payload: TelegramUserPreferenceUpdate,
    db: Session = Depends(get_db),
) -> TelegramUserRead:
    return UserService(db).update_preferences(user_id, payload)

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.announcement import AnnouncementCreate, AnnouncementRead
from app.services.announcement_service import AnnouncementService

router = APIRouter(prefix="/announcements", tags=["announcements"])


@router.get("", response_model=list[AnnouncementRead])
async def list_announcements(db: Session = Depends(get_db)) -> list[AnnouncementRead]:
    return AnnouncementService(db).list_announcements()


@router.post("", response_model=AnnouncementRead, status_code=status.HTTP_201_CREATED)
async def create_announcement(payload: AnnouncementCreate, db: Session = Depends(get_db)) -> AnnouncementRead:
    return AnnouncementService(db).create_announcement(payload)


@router.post("/{announcement_id}/send", response_model=AnnouncementRead)
async def mark_announcement_sent(announcement_id: int, db: Session = Depends(get_db)) -> AnnouncementRead:
    return AnnouncementService(db).mark_sent(announcement_id)

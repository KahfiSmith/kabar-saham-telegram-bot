from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.announcement import AnnouncementCreate, AnnouncementRead
from app.services.announcement_service import AnnouncementService

router = APIRouter(prefix="/announcements", tags=["announcements"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=list[AnnouncementRead])
async def list_announcements(db: Session = Depends(get_db)) -> list[AnnouncementRead]:
    return AnnouncementService(db).list_announcements()


@router.post("", response_model=AnnouncementRead, status_code=status.HTTP_201_CREATED)
async def create_announcement(payload: AnnouncementCreate, db: Session = Depends(get_db)) -> AnnouncementRead:
    return AnnouncementService(db).create_announcement(payload)


@router.post("/{announcement_id}/send", response_model=AnnouncementRead)
async def send_announcement(announcement_id: int, db: Session = Depends(get_db)) -> AnnouncementRead:
    return await AnnouncementService(db).send_announcement(announcement_id)


@router.delete("/{announcement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_announcement(announcement_id: int, db: Session = Depends(get_db)) -> None:
    AnnouncementService(db).delete_announcement(announcement_id)

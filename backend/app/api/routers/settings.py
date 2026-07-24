from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.source import SourceCreate, SourceRead, SourceUpdate
from app.services.source_service import SourceService

router = APIRouter(prefix="/sources", tags=["sources"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=list[SourceRead])
async def list_sources(db: Session = Depends(get_db)) -> list[SourceRead]:
    return SourceService(db).list_sources()


@router.post("", response_model=SourceRead, status_code=status.HTTP_201_CREATED)
async def create_source(payload: SourceCreate, db: Session = Depends(get_db)) -> SourceRead:
    return SourceService(db).create_source(payload)


@router.patch("/{source_id}", response_model=SourceRead)
async def update_source(source_id: int, payload: SourceUpdate, db: Session = Depends(get_db)) -> SourceRead:
    return SourceService(db).update_source(source_id, payload)

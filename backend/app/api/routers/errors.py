from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.error_log import ErrorLogRead
from app.services.error_service import ErrorService

router = APIRouter(prefix="/errors", tags=["errors"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=list[ErrorLogRead])
async def list_errors(db: Session = Depends(get_db)) -> list[ErrorLogRead]:
    return ErrorService(db).list_errors()


@router.patch("/{error_id}/resolve", response_model=ErrorLogRead)
async def resolve_error(error_id: int, db: Session = Depends(get_db)) -> ErrorLogRead:
    return ErrorService(db).resolve_error(error_id)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_admin
from app.schemas.overview import OverviewRead
from app.services.overview_service import OverviewService

router = APIRouter(prefix="/overview", tags=["overview"], dependencies=[Depends(get_current_admin)])


@router.get("", response_model=OverviewRead)
async def get_overview(db: Session = Depends(get_db)) -> OverviewRead:
    return OverviewService(db).get_overview()

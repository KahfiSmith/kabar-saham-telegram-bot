from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.schemas.source import SourceCreate, SourceUpdate


class SourceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Source]:
        return list(self.db.scalars(select(Source).order_by(Source.name.asc())).all())

    def list_active_collectable(self) -> list[Source]:
        return list(
            self.db.scalars(
                select(Source)
                .where(Source.is_active.is_(True), Source.type.in_(["rss", "scraper"]))
                .order_by(Source.name.asc())
            ).all()
        )

    def list_active_rss(self) -> list[Source]:
        return self.list_active_collectable()

    def get_by_url(self, url: str) -> Source | None:
        return self.db.scalar(select(Source).where(Source.url == url).limit(1))

    def create(self, payload: SourceCreate) -> Source:
        source = Source(**payload.model_dump(mode="json"))
        self.db.add(source)
        self.db.commit()
        self.db.refresh(source)
        return source

    def update(self, source_id: int, payload: SourceUpdate) -> Source:
        source = self.db.get(Source, source_id)
        if source is None:
            raise HTTPException(status_code=404, detail="Source not found")
        for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
            setattr(source, key, value)
        self.db.commit()
        self.db.refresh(source)
        return source

    def create_if_missing(self, payload: SourceCreate) -> tuple[Source, bool]:
        existing = self.get_by_url(str(payload.url))
        if existing is not None:
            return existing, False

        source = Source(**payload.model_dump(mode="json"))
        self.db.add(source)
        self.db.flush()
        return source, True

    def mark_checked(self, source: Source, checked_at: datetime, status: str) -> Source:
        source.last_checked_at = checked_at
        source.status = status
        self.db.flush()
        return source

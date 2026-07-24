import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db, get_current_admin
from app.core.database import Base
from app.main import app
from app.models import Article, TelegramUser


@pytest.mark.asyncio
async def test_health_check() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_list_news_returns_paginated_response() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        for index in range(20):
            db.add(
                Article(
                    title=f"News {index}",
                    url=f"https://example.com/news-{index}",
                    source="Example",
                    status="pending",
                )
            )
        db.commit()

    async def override_get_db():
        with Session() as db:
            yield db

    async def override_get_current_admin():
        return "admin"

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_admin] = override_get_current_admin
    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/news", params={"limit": 15, "offset": 15})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 20
    assert data["limit"] == 15
    assert data["offset"] == 15
    assert len(data["items"]) == 5


@pytest.mark.asyncio
async def test_update_user_preferences() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        user = TelegramUser(
            telegram_user_id=123,
            username="kahfi",
            first_name="Kahfi",
            status="active",
        )
        db.add(user)
        db.commit()
        user_id = user.id

    async def override_get_db():
        with Session() as db:
            yield db

    async def override_get_current_admin():
        return "admin"

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_admin] = override_get_current_admin
    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.patch(
                f"/api/users/{user_id}/preferences",
                json={"quiet_start_hour": 22, "quiet_end_hour": 6, "max_news_per_day": 720},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["quiet_start_hour"] == 22
    assert data["quiet_end_hour"] == 6
    assert data["max_news_per_day"] == 720

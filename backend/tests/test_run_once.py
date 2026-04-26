import pytest

from app.workers import run_once as run_once_worker


@pytest.mark.asyncio
async def test_run_once_fetches_then_sends(monkeypatch) -> None:
    calls: list[str] = []

    def fake_fetch_news_from_sources(db):
        calls.append("fetch")
        return {
            "sources": 1,
            "collected": 2,
            "filtered": 0,
            "inserted": 1,
            "duplicates": 1,
            "errors": 0,
        }

    async def fake_send_pending_articles(db, limit=None):
        calls.append(f"send:{limit}")
        return {
            "pending": 1,
            "sent": 1,
            "failed": 0,
            "skipped": 0,
        }

    def fake_cleanup_old_articles(db):
        calls.append("cleanup")
        return {
            "retention_days": 7,
            "deleted": 2,
        }

    class FakeSession:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return None

        def commit(self):
            calls.append("commit")

    monkeypatch.setattr(run_once_worker, "SessionLocal", FakeSession)
    monkeypatch.setattr(run_once_worker, "fetch_news_from_sources", fake_fetch_news_from_sources)
    monkeypatch.setattr(run_once_worker, "send_pending_articles", fake_send_pending_articles)
    monkeypatch.setattr(run_once_worker, "cleanup_old_articles", fake_cleanup_old_articles)

    result = await run_once_worker.run_once(send_limit=5)

    assert calls == ["fetch", "send:5", "cleanup", "commit"]
    assert result["fetch"]["inserted"] == 1
    assert result["send"]["sent"] == 1
    assert result["cleanup"]["deleted"] == 2

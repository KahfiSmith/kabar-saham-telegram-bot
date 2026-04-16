from app.collectors.base import BaseCollector, CollectedArticle


class ScraperCollector(BaseCollector):
    async def collect(self) -> list[CollectedArticle]:
        return []

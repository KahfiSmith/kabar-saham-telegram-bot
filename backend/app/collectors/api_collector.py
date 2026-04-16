from app.collectors.base import BaseCollector, CollectedArticle


class APICollector(BaseCollector):
    async def collect(self) -> list[CollectedArticle]:
        return []

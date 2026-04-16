from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class CollectedArticle:
    title: str
    url: str
    source: str
    published_at: datetime | None = None
    summary: str | None = None


class BaseCollector:
    def collect(self) -> list[CollectedArticle]:
        raise NotImplementedError

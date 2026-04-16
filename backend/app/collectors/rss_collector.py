from calendar import timegm
from datetime import UTC, datetime
from time import struct_time

import feedparser
from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector, CollectedArticle


def _parse_feed_datetime(value: struct_time | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromtimestamp(timegm(value), tz=UTC)


def _clean_summary(value: str | None) -> str | None:
    if not value:
        return None

    soup = BeautifulSoup(value, "html.parser")
    for image in soup.find_all("img"):
        image.decompose()

    text = soup.get_text(" ", strip=True)
    return text or None


class RSSCollector(BaseCollector):
    def __init__(self, source_name: str, feed_url: str) -> None:
        self.source_name = source_name
        self.feed_url = feed_url

    def collect(self) -> list[CollectedArticle]:
        feed = feedparser.parse(self.feed_url)
        if feed.bozo and not feed.entries:
            raise ValueError(f"Could not parse RSS feed: {self.feed_url}")

        articles: list[CollectedArticle] = []
        for entry in feed.entries:
            title = entry.get("title")
            url = entry.get("link")
            if not title or not url:
                continue

            articles.append(
                CollectedArticle(
                    title=title,
                    url=url,
                    source=self.source_name,
                    published_at=_parse_feed_datetime(
                        entry.get("published_parsed") or entry.get("updated_parsed")
                    ),
                    summary=_clean_summary(entry.get("summary")),
                )
            )
        return articles

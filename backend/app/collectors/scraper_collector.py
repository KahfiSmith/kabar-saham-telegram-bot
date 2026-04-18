from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector, CollectedArticle


class ScraperCollector(BaseCollector):
    def __init__(self, source_name: str, page_url: str) -> None:
        self.source_name = source_name
        self.page_url = page_url

    def collect(self) -> list[CollectedArticle]:
        response = httpx.get(
            self.page_url,
            follow_redirects=True,
            timeout=20,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; KabarSahamBot/0.1; +https://localhost)",
            },
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "img", "svg"]):
            tag.decompose()

        articles: list[CollectedArticle] = []
        seen_urls: set[str] = set()
        source_host = urlparse(self.page_url).netloc

        for anchor in soup.find_all("a", href=True):
            title = " ".join(anchor.get_text(" ", strip=True).split())
            if len(title) < 12:
                continue

            url = urljoin(self.page_url, anchor["href"])
            parsed_url = urlparse(url)
            if parsed_url.scheme not in {"http", "https"}:
                continue
            if parsed_url.netloc != source_host:
                continue
            if url in seen_urls:
                continue

            seen_urls.add(url)
            articles.append(
                CollectedArticle(
                    title=title[:512],
                    url=url,
                    source=self.source_name,
                )
            )

            if len(articles) >= 50:
                break

        return articles

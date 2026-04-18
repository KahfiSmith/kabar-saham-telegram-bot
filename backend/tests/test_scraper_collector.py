import httpx

from app.collectors.scraper_collector import ScraperCollector


def test_scraper_collector_extracts_internal_article_links(monkeypatch) -> None:
    html = """
    <html>
      <body>
        <a href="/artikel/saham-bbca-naik">Saham BBCA naik setelah laporan keuangan</a>
        <a href="https://external.example.com/news">Saham luar situs</a>
        <a href="/short">Home</a>
        <a href="/artikel/saham-bbca-naik">Saham BBCA naik setelah laporan keuangan</a>
      </body>
    </html>
    """

    def fake_get(*args, **kwargs):
        return httpx.Response(200, text=html, request=httpx.Request("GET", "https://example.com"))

    monkeypatch.setattr("app.collectors.scraper_collector.httpx.get", fake_get)

    articles = ScraperCollector("Example", "https://example.com/news").collect()

    assert len(articles) == 1
    assert articles[0].title == "Saham BBCA naik setelah laporan keuangan"
    assert articles[0].url == "https://example.com/artikel/saham-bbca-naik"

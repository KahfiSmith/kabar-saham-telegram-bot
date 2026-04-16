from app.collectors.base import CollectedArticle
from app.services.news_filter_service import is_stock_related


def test_stock_filter_accepts_market_terms() -> None:
    article = CollectedArticle(
        title="IHSG naik, saham bank besar diburu investor asing",
        url="https://example.com/stock",
        source="Example",
    )

    assert is_stock_related(article) is True


def test_stock_filter_accepts_common_tickers() -> None:
    article = CollectedArticle(
        title="BBCA cetak laba baru",
        url="https://example.com/bbca",
        source="Example",
    )

    assert is_stock_related(article) is True


def test_stock_filter_rejects_general_business_news() -> None:
    article = CollectedArticle(
        title="Harga minyak dunia turun setelah data ekonomi Amerika",
        url="https://example.com/oil",
        source="Example",
    )

    assert is_stock_related(article) is False

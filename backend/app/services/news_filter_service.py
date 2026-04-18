from app.collectors.base import CollectedArticle

STOCK_KEYWORDS = {
    "saham",
    "ihsg",
    "idx",
    "bei",
    "bursa",
    "emiten",
    "investor",
    "sekuritas",
    "dividen",
    "ipo",
    "rights issue",
    "right issue",
    "buyback",
    "market cap",
    "kapitalisasi pasar",
    "reksadana",
    "reksa dana",
    "obligasi",
    "sukuk",
    "waran",
    "suspensi",
    "auto reject",
    "ara",
    "arb",
    "net buy",
    "net sell",
    "asing",
    "broker",
    "blue chip",
    "lq45",
    "idx30",
    "kompas100",
}

STOCK_TICKERS = {
    "aadi",
    "admr",
    "adro",
    "agii",
    "antm",
    "asii",
    "bipi",
    "bren",
    "brms",
    "brpt",
    "bull",
    "buva",
    "cuan",
    "data",
    "dewa",
    "dssa",
    "emtk",
    "enrg",
    "icbp",
    "impc",
    "indf",
    "inet",
    "inkp",
    "isat",
    "ketr",
    "medc",
    "mina",
    "pada",
    "padi",
    "ptro",
    "rmko",
    "simp",
    "tpia",
    "vktr",
}


def is_stock_related(article: CollectedArticle) -> bool:
    text = f"{article.title} {article.summary or ''}".casefold()
    words = set(text.replace(".", " ").replace(",", " ").replace(":", " ").split())

    if any(keyword in text for keyword in STOCK_KEYWORDS):
        return True

    return bool(words & STOCK_TICKERS)

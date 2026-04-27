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
    "gorengan",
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
    "bmri",
    "bbca",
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
    "mdka",
    "mina",
    "pada",
    "padi",
    "ptro",
    "rmko",
    "simp",
    "tpia",
    "vktr",
    "essa",
}


def is_stock_related(article: CollectedArticle) -> bool:
    raw_text = f"{article.title} {article.summary or ''}"
    text = raw_text.casefold()
    words = set(raw_text.replace(".", " ").replace(",", " ").replace(":", " ").split())

    if any(keyword in text for keyword in STOCK_KEYWORDS):
        return True

    return any(word.isupper() and word.casefold() in STOCK_TICKERS for word in words)

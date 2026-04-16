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
    "bbca",
    "bbri",
    "bmri",
    "bbni",
    "tlkm",
    "asii",
    "unvr",
    "goto",
    "amrt",
    "brpt",
    "bren",
    "cuan",
    "admr",
    "adaro",
    "ptba",
    "antm",
    "mdka",
    "tins",
    "inka",
    "isata",
    "excl",
    "tbig",
    "towa",
    "mapi",
    "icbp",
    "indf",
    "cpin",
    "jpfa",
    "smgr",
    "intp",
}


def is_stock_related(article: CollectedArticle) -> bool:
    text = f"{article.title} {article.summary or ''}".casefold()
    words = set(text.replace(".", " ").replace(",", " ").replace(":", " ").split())

    if any(keyword in text for keyword in STOCK_KEYWORDS):
        return True

    return bool(words & STOCK_TICKERS)

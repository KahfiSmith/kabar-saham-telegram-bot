from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.repositories.source_repository import SourceRepository
from app.schemas.source import SourceCreate

DEFAULT_SOURCES = [
    {
        "name": "CNBC Indonesia Market",
        "type": "rss",
        "url": "https://www.cnbcindonesia.com/market/rss",
        "is_active": True,
    },
    {
        "name": "Kontan Investasi",
        "type": "rss",
        "url": "https://investasi.kontan.co.id/rss",
        "is_active": True,
    },
    {
        "name": "Indo Premier Sekuritas",
        "type": "scraper",
        "url": "https://www.indopremier.com/ipotnews/",
        "is_active": True,
    },
    {
        "name": "Investor.id",
        "type": "scraper",
        "url": "https://investor.id/market",
        "is_active": True,
    },
    {
        "name": "Bursa Efek Indonesia",
        "type": "scraper",
        "url": "https://www.idx.id/id/berita/pengumuman",
        "is_active": True,
    },
    # {
    #     "name": "Bisnis Market",
    #     "type": "rss",
    #     "url": "https://market.bisnis.com/rss",
    #     "is_active": False,
    # },
    # {
    #     "name": "Mikirduit",
    #     "type": "rss",
    #     "url": "https://www.mikirduit.com/rss/",
    #     "is_active": False,
    # },
    # {
    #     "name": "EmitenNews",
    #     "type": "scraper",
    #     "url": "https://www.emitennews.com/",
    #     "is_active": False,
    # },
]


def seed_default_sources(db: Session) -> dict[str, int]:
    repository = SourceRepository(db)
    created = 0
    skipped = 0

    for source in DEFAULT_SOURCES:
        _, was_created = repository.create_if_missing(SourceCreate(**source))
        if was_created:
            created += 1
        else:
            skipped += 1

    db.commit()
    return {"created": created, "skipped": skipped}


def main() -> None:
    with SessionLocal() as db:
        result = seed_default_sources(db)
    print(f"Seeded sources: created={result['created']} skipped={result['skipped']}")


if __name__ == "__main__":
    main()

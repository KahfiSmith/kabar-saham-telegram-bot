import asyncio
from argparse import ArgumentParser

from app.core.database import SessionLocal
from app.workers.cleanup_old_news import cleanup_old_articles
from app.workers.fetch_news import fetch_news_from_sources
from app.workers.send_pending_news import send_pending_articles


async def run_once(send_limit: int | None = None) -> dict[str, dict[str, int]]:
    with SessionLocal() as db:
        fetch_result = fetch_news_from_sources(db)
        send_result = await send_pending_articles(db, limit=send_limit)
        cleanup_result = cleanup_old_articles(db)
        db.commit()

    return {
        "fetch": fetch_result,
        "send": send_result,
        "cleanup": cleanup_result,
    }


def main() -> None:
    parser = ArgumentParser(description="Fetch RSS news once, then send pending Telegram articles once.")
    parser.add_argument("--send-limit", type=int, default=None, help="Maximum pending articles to send.")
    args = parser.parse_args()

    result = asyncio.run(run_once(send_limit=args.send_limit))
    fetch = result["fetch"]
    send = result["send"]
    cleanup = result["cleanup"]

    print(
        "Run once complete: "
        f"fetch_sources={fetch['sources']} fetch_collected={fetch['collected']} "
        f"fetch_filtered={fetch['filtered']} fetch_inserted={fetch['inserted']} "
        f"fetch_duplicates={fetch['duplicates']} fetch_errors={fetch['errors']} "
        f"send_pending={send['pending']} send_sent={send['sent']} "
        f"send_failed={send['failed']} send_skipped={send['skipped']} "
        f"cleanup_deleted={cleanup['deleted']}"
    )


if __name__ == "__main__":
    main()

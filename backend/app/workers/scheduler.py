import asyncio
from argparse import ArgumentParser
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from app.core.config import settings
from app.workers.run_once import run_once


def _run_cycle(send_limit: int | None) -> None:
    started_at = datetime.now().isoformat(timespec="seconds")
    print(f"[{started_at}] Scheduler cycle started")
    result = asyncio.run(run_once(send_limit=send_limit))
    fetch = result["fetch"]
    send = result["send"]
    finished_at = datetime.now().isoformat(timespec="seconds")
    print(
        f"[{finished_at}] Scheduler cycle finished: "
        f"inserted={fetch['inserted']} filtered={fetch['filtered']} "
        f"duplicates={fetch['duplicates']} fetch_errors={fetch['errors']} "
        f"sent={send['sent']} failed={send['failed']} skipped={send['skipped']}"
    )


def main() -> None:
    parser = ArgumentParser(description="Run RSS fetch and Telegram send on an interval.")
    parser.add_argument(
        "--interval-minutes",
        type=int,
        default=settings.news_fetch_interval_minutes,
        help="How often to run fetch+send cycle.",
    )
    parser.add_argument("--send-limit", type=int, default=10, help="Maximum articles to send per cycle.")
    parser.add_argument("--run-immediately", action="store_true", help="Run one cycle before waiting.")
    args = parser.parse_args()

    if args.run_immediately:
        _run_cycle(send_limit=args.send_limit)

    scheduler = BlockingScheduler(timezone="Asia/Jakarta")
    scheduler.add_job(
        _run_cycle,
        "interval",
        minutes=args.interval_minutes,
        args=[args.send_limit],
        id="fetch-and-send-news",
        max_instances=1,
        coalesce=True,
    )

    print(
        "Scheduler started: "
        f"interval_minutes={args.interval_minutes} send_limit={args.send_limit}. "
        "Press Ctrl+C to stop."
    )
    scheduler.start()


if __name__ == "__main__":
    main()

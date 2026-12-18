"""Entrypoint wrapping scrape, delta detection, Gemini upload, and run logging."""

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys
import time

from src.assistant import ask_assistant
from src.chunker import estimate_chunks
from src.config import load_settings
from src.scraper import scrape_articles_to_dir
from src.uploader import SyncSummary, sync_articles_to_gemini

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("sync-job")


def write_run_artifacts(
    logs_dir: Path,
    summary: SyncSummary,
    duration_seconds: float,
    mode: str,
) -> dict:
    """Persist structured JSON and human-readable log for the latest run."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "timestamp_utc": timestamp,
        "mode": mode,
        "duration_seconds": round(duration_seconds, 2),
        **asdict(summary),
    }

    (logs_dir / "last_run.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )

    log_line = (
        f"[{timestamp}] mode={mode} store={summary.store_name} "
        f"scraped={summary.files_scraped} uploaded={summary.files_uploaded} "
        f"added={summary.added} updated={summary.updated} skipped={summary.skipped} "
        f"chunks_embedded={summary.chunks_embedded_this_run} "
        f"total_chunks_est={summary.total_chunks_estimated} "
        f"errors={len(summary.errors)} duration={duration_seconds:.2f}s\n"
    )
    with (logs_dir / "last_run.log").open("a", encoding="utf-8") as fh:
        fh.write(log_line)

    return payload


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape help center articles and sync deltas to Gemini File Search."
    )
    parser.add_argument(
        "--scrape-only",
        action="store_true",
        help="Only scrape and clean Markdown files without calling Gemini API.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Scrape and compute delta counts against local state without uploading.",
    )
    parser.add_argument(
        "--max-articles",
        type=int,
        default=None,
        help="Override MAX_ARTICLES (0 fetches all published articles).",
    )
    parser.add_argument(
        "--ask",
        type=str,
        default=None,
        help="Query the configured Gemini File Search assistant instead of syncing.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    settings = load_settings()

    if args.ask:
        answer = ask_assistant(args.ask)
        print(answer)
        return 0

    max_articles = (
        args.max_articles if args.max_articles is not None else settings.max_articles
    )

    started = time.monotonic()
    articles = scrape_articles_to_dir(
        output_dir=settings.articles_dir,
        base_url=settings.help_center_base_url,
        locale=settings.help_center_locale,
        max_articles=max_articles,
        priority_article_ids=settings.priority_article_ids,
    )

    if args.scrape_only:
        total_chunks = sum(
            estimate_chunks(
                a.markdown,
                settings.chunk_max_tokens,
                settings.chunk_overlap_tokens,
            ).estimated_chunks
            for a in articles
        )
        summary = SyncSummary(
            store_name="(scrape-only)",
            files_scraped=len(articles),
            files_uploaded=0,
            added=0,
            updated=0,
            skipped=len(articles),
            chunks_embedded_this_run=0,
            total_chunks_estimated=total_chunks,
            errors=[],
        )
        mode = "scrape-only"
    else:
        summary = sync_articles_to_gemini(
            articles=articles,
            api_key=settings.gemini_api_key,
            state_file=settings.state_file,
            store_name=settings.file_search_store_name,
            store_display_name=settings.file_search_store_display_name,
            chunk_max_tokens=settings.chunk_max_tokens,
            chunk_overlap_tokens=settings.chunk_overlap_tokens,
            dry_run=args.dry_run,
        )
        mode = "dry-run" if args.dry_run else "full-sync"

    duration = time.monotonic() - started
    payload = write_run_artifacts(settings.logs_dir, summary, duration, mode)
    print(json.dumps(payload, indent=2))

    if summary.errors:
        logger.error("Sync finished with %d error(s).", len(summary.errors))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

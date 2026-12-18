"""Unit tests for config env fallback, CLI modes, and run log artifacts."""

import json
from unittest.mock import patch

import main as cli
from src.config import load_settings
from src.scraper import ScrapedArticle
from src.uploader import SyncSummary


def test_load_settings_supports_api_key_alias(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setenv("API_KEY", "alias-key-123")

    settings = load_settings(root_dir=tmp_path)
    assert settings.gemini_api_key == "alias-key-123"


def test_write_run_artifacts_creates_json_and_appends_log(tmp_path):
    summary = SyncSummary(
        store_name="fileSearchStores/demo",
        files_scraped=39,
        files_uploaded=1,
        added=0,
        updated=1,
        skipped=38,
        chunks_embedded_this_run=5,
        total_chunks_estimated=319,
        errors=[],
    )
    payload = cli.write_run_artifacts(tmp_path, summary, duration_seconds=2.345, mode="full-sync")

    assert payload["updated"] == 1
    assert payload["duration_seconds"] == 2.35
    saved_json = json.loads((tmp_path / "last_run.json").read_text(encoding="utf-8"))
    assert saved_json["store_name"] == "fileSearchStores/demo"
    log_text = (tmp_path / "last_run.log").read_text(encoding="utf-8")
    assert "updated=1 skipped=38" in log_text


def test_main_scrape_only_and_error_exit_codes(tmp_path):
    fake_settings = load_settings(root_dir=tmp_path)
    fake_article = ScrapedArticle(
        article_id=1,
        title="Guide",
        slug="guide",
        filename="guide.md",
        html_url="https://example.com/1",
        updated_at="2026-12-18T00:00:00Z",
        markdown="# Guide\n\nArticle URL: https://example.com/1\n\nBody\n",
        content_hash="abc",
        file_path=tmp_path / "guide.md",
    )

    with (
        patch("main.load_settings", return_value=fake_settings),
        patch("main.scrape_articles_to_dir", return_value=[fake_article]),
    ):
        assert cli.main(["--scrape-only"]) == 0

    failing_summary = SyncSummary(
        store_name="fileSearchStores/demo",
        files_scraped=1,
        files_uploaded=0,
        added=0,
        updated=0,
        skipped=0,
        chunks_embedded_this_run=0,
        total_chunks_estimated=1,
        errors=["upload failed"],
    )
    with (
        patch("main.load_settings", return_value=fake_settings),
        patch("main.scrape_articles_to_dir", return_value=[fake_article]),
        patch("main.sync_articles_to_gemini", return_value=failing_summary),
    ):
        assert cli.main([]) == 1


def test_main_ask_prints_response(capsys):
    with patch("main.ask_assistant", return_value="Article URL: https://example.com/yt"):
        exit_code = cli.main(["--ask", "How do I add a YouTube video?"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Article URL: https://example.com/yt" in captured.out

"""Unit tests for Zendesk HTML cleaning, Markdown conversion, and scraping."""

from unittest.mock import MagicMock, patch

from src.scraper import (
    _get_json_with_retry,
    build_slug,
    compute_content_hash,
    html_to_clean_markdown,
    render_article_markdown,
    scrape_articles_to_dir,
)


def test_html_to_clean_markdown_strips_noise_and_preserves_structure():
    html = """
    <nav class="top-nav"><a href="/home">Home</a></nav>
    <div class="cookie-banner">Accept cookies</div>
    <article>
      <h2>Setup Steps</h2>
      <p>Read <a href="/hc/en-us/articles/123-guide">the guide</a> or jump to <a href="#faq">FAQ</a>.</p>
      <pre><code class="language-json">{"status": "ok"}</code></pre>
      <iframe src="https://ads.example.com"></iframe>
      <script>alert("xss")</script>
    </article>
    <footer>Copyright</footer>
    """
    md = html_to_clean_markdown(html)

    assert "## Setup Steps" in md
    assert "[the guide](/hc/en-us/articles/123-guide)" in md
    assert "[FAQ](#faq)" in md
    assert "```json\n{\"status\": \"ok\"}\n```" in md
    assert "Accept cookies" not in md
    assert "Copyright" not in md
    assert "alert(" not in md
    assert "ads.example.com" not in md


def test_html_to_clean_markdown_preserves_video_title_link():
    html = '<p><video title="How to Turn Off AI Tools" src="https://example.com/demo.mp4"></video></p>'
    md = html_to_clean_markdown(html)
    assert md == "[How to Turn Off AI Tools](https://example.com/demo.mp4)"


def test_build_slug_prefers_url_slug_and_falls_back_to_title():
    assert (
        build_slug(
            "How to Use YouTube with OptiSigns",
            "https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns",
        )
        == "how-to-use-youtube-with-optisigns"
    )
    assert build_slug("Hello, World! (v2)") == "hello-world-v2"


def test_render_article_markdown_includes_article_url_and_deterministic_hash():
    md_a = render_article_markdown(
        title="Sample Title",
        html_url="https://support.optisigns.com/hc/en-us/articles/1-Sample",
        updated_at="2026-12-01T00:00:00Z",
        body_html="<p>Hello world</p>",
    )
    md_b = render_article_markdown(
        title="Sample Title",
        html_url="https://support.optisigns.com/hc/en-us/articles/1-Sample",
        updated_at="2026-12-01T00:00:00Z",
        body_html="<p>Hello world</p>",
    )
    assert "Article URL: https://support.optisigns.com/hc/en-us/articles/1-Sample" in md_a
    assert compute_content_hash(md_a) == compute_content_hash(md_b)


def test_scrape_articles_to_dir_handles_duplicate_slugs(tmp_path):
    mock_session = MagicMock()
    page_resp = MagicMock()
    page_resp.status_code = 200
    page_resp.json.return_value = {
        "articles": [
            {
                "id": 101,
                "title": "Duplicate Name",
                "html_url": "https://support.optisigns.com/hc/en-us/articles/101-Duplicate-Name",
                "updated_at": "2026-12-01T00:00:00Z",
                "draft": False,
                "body": "<p>First</p>",
            },
            {
                "id": 102,
                "title": "Duplicate Name",
                "html_url": "https://support.optisigns.com/hc/en-us/articles/102-Duplicate-Name",
                "updated_at": "2026-12-02T00:00:00Z",
                "draft": False,
                "body": "<p>Second</p>",
            },
            {
                "id": 103,
                "title": "Draft Article",
                "html_url": "https://support.optisigns.com/hc/en-us/articles/103-Draft",
                "updated_at": "2026-12-02T00:00:00Z",
                "draft": True,
                "body": "<p>Should skip</p>",
            },
        ],
        "next_page": None,
    }
    mock_session.get.return_value = page_resp

    scraped = scrape_articles_to_dir(
        output_dir=tmp_path,
        base_url="https://support.optisigns.com",
        max_articles=0,
        session=mock_session,
    )

    assert len(scraped) == 2
    assert (tmp_path / "duplicate-name.md").exists()
    assert (tmp_path / "duplicate-name-102.md").exists()


def test_get_json_with_retry_handles_rate_limit():
    mock_session = MagicMock()
    rate_limited = MagicMock(status_code=429, headers={"Retry-After": "1"})
    ok_resp = MagicMock(status_code=200)
    ok_resp.json.return_value = {"articles": []}
    mock_session.get.side_effect = [rate_limited, ok_resp]

    with patch("src.scraper.time.sleep") as mock_sleep:
        payload = _get_json_with_retry(mock_session, "https://example.com/api")

    assert payload == {"articles": []}
    mock_sleep.assert_called_once_with(1.0)

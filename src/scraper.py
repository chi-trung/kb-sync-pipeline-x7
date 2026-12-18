"""Zendesk Help Center scraper and HTML-to-Markdown cleaner."""

from dataclasses import dataclass
import hashlib
import logging
from pathlib import Path
import re
import time
from typing import Iterable
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from markdownify import MarkdownConverter
import requests

logger = logging.getLogger(__name__)

NOISE_TAGS = ("nav", "header", "footer", "aside", "script", "style", "noscript", "iframe", "svg", "form", "button")
NOISE_SELECTORS = (
    ".breadcrumbs",
    ".article-sidebar",
    ".article-votes",
    ".article-comments",
    ".article-relatives",
    ".related-articles",
    ".share",
    "[role='navigation']",
)
NOISE_CLASS_RE = re.compile(r"(cookie|banner|advert|sidebar|breadcrumb|nav-)", re.IGNORECASE)


@dataclass(frozen=True)
class ScrapedArticle:
    """Normalized article ready for writing and delta comparison."""

    article_id: int
    title: str
    slug: str
    filename: str
    html_url: str
    updated_at: str
    markdown: str
    content_hash: str
    file_path: Path | None = None


class _PreservingMarkdownConverter(MarkdownConverter):
    """Custom converter keeping fenced code blocks, ATX headings, and relative links."""

    def convert_pre(self, el, text, parent_tags=None):  # noqa: D401
        code_el = el.find("code")
        language = ""
        if code_el:
            for cls in code_el.get("class") or []:
                if cls.startswith("language-"):
                    language = cls.removeprefix("language-")
                    break
            raw_code = code_el.get_text()
        else:
            raw_code = el.get_text()

        cleaned_code = raw_code.strip("\n")
        return f"\n\n```{language}\n{cleaned_code}\n```\n\n"

    def convert_a(self, el, text, parent_tags=None):
        href = (el.get("href") or "").strip()
        label = (text or "").strip()
        if not href:
            return label
        if not label:
            label = href
        title = (el.get("title") or "").strip()
        if title:
            return f'[{label}]({href} "{title}")'
        return f"[{label}]({href})"

    def convert_video(self, el, text, parent_tags=None):
        src = (el.get("src") or "").strip()
        if not src:
            source_el = el.find("source")
            src = (source_el.get("src") or "").strip() if source_el else ""
        if not src:
            return ""
        label = (el.get("title") or "").strip() or "Video"
        return f"[{label}]({src})"


def html_to_clean_markdown(html: str) -> str:
    """Strip navigation/ads/embeds from article HTML and convert to clean Markdown."""
    if not html or not html.strip():
        return ""

    soup = BeautifulSoup(html, "html.parser")

    for tag_name in NOISE_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    for selector in NOISE_SELECTORS:
        for tag in soup.select(selector):
            tag.decompose()

    for tag in list(soup.find_all(True)):
        attrs = getattr(tag, "attrs", None) or {}
        classes = " ".join(attrs.get("class") or [])
        elem_id = attrs.get("id") or ""
        if NOISE_CLASS_RE.search(classes) or NOISE_CLASS_RE.search(elem_id):
            tag.decompose()

    # Unwrap decorative span tags while keeping inner text/markup intact.
    for span in soup.find_all("span"):
        span.unwrap()

    converter = _PreservingMarkdownConverter(
        heading_style="ATX",
        bullets="-",
        strip=["script", "style"],
    )
    markdown = converter.convert_soup(soup)

    # Normalize whitespace and collapse 3+ consecutive newlines.
    lines = [line.rstrip() for line in markdown.replace("\r\n", "\n").splitlines()]
    normalized = "\n".join(lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    return normalized


def build_slug(title: str, html_url: str = "") -> str:
    """Extract a clean lowercase filesystem slug from Zendesk URL or title."""
    candidate = ""
    if html_url:
        last_segment = urlparse(html_url).path.rstrip("/").split("/")[-1]
        # Zendesk URLs look like `<id>-<slug-text>`
        match = re.match(r"^\d+-(.+)$", last_segment)
        candidate = match.group(1) if match else last_segment

    if not candidate:
        candidate = title

    slug = re.sub(r"[^a-zA-Z0-9]+", "-", candidate.lower()).strip("-")
    return slug or "article"


def render_article_markdown(title: str, html_url: str, updated_at: str, body_html: str) -> str:
    """Build the final Markdown document including required Article URL metadata."""
    body_md = html_to_clean_markdown(body_html)
    parts = [
        f"# {title.strip()}",
        "",
        f"Article URL: {html_url.strip()}",
        f"Last Updated: {updated_at.strip()}",
        "",
        body_md,
        "",
    ]
    return "\n".join(parts)


def compute_content_hash(markdown: str) -> str:
    """Compute deterministic SHA-256 hex digest for delta detection."""
    return hashlib.sha256(markdown.encode("utf-8")).hexdigest()


def _get_json_with_retry(
    http: requests.Session,
    url: str,
    timeout: int = 30,
    max_attempts: int = 3,
) -> dict | None:
    """GET JSON with polite backoff on HTTP 429/5xx; returns None on 404."""
    for attempt in range(max_attempts):
        resp = http.get(url, timeout=timeout)
        if resp.status_code == 404:
            return None
        if resp.status_code == 429 or resp.status_code >= 500:
            if attempt < max_attempts - 1:
                retry_after = resp.headers.get("Retry-After")
                delay = float(retry_after) if retry_after and retry_after.isdigit() else float(2**attempt)
                time.sleep(min(delay, 10.0))
                continue
        resp.raise_for_status()
        return resp.json()
    return None


def fetch_zendesk_articles(
    base_url: str,
    locale: str = "en-us",
    max_articles: int = 40,
    priority_article_ids: Iterable[int] = (),
    session: requests.Session | None = None,
    timeout: int = 30,
) -> list[dict]:
    """Fetch published Help Center articles from Zendesk API with pagination."""
    http = session or requests.Session()
    next_url: str | None = (
        f"{base_url.rstrip('/')}/api/v2/help_center/{locale}/articles.json?per_page=100"
    )
    collected: list[dict] = []
    seen_ids: set[int] = set()

    # Reserve slots for priority articles if max_articles caps the total pull.
    priority_list = list(priority_article_ids)
    regular_limit = (
        max(0, max_articles - len(priority_list)) if max_articles > 0 else 0
    )

    if max_articles <= 0 or regular_limit > 0:
        while next_url:
            payload = _get_json_with_retry(http, next_url, timeout=timeout)
            if not payload:
                break

            for article in payload.get("articles", []):
                if article.get("draft") or not article.get("body"):
                    continue
                article_id = int(article["id"])
                if article_id in seen_ids:
                    continue
                seen_ids.add(article_id)
                collected.append(article)
                if max_articles > 0 and len(collected) >= regular_limit:
                    break

            if max_articles > 0 and len(collected) >= regular_limit:
                break
            next_url = payload.get("next_page")

    # Ensure key reference articles (e.g. YouTube guide) are included when capped.
    for article_id in priority_list:
        if max_articles > 0 and len(collected) >= max_articles:
            break
        if article_id in seen_ids:
            continue
        detail_url = (
            f"{base_url.rstrip('/')}/api/v2/help_center/{locale}/articles/{article_id}.json"
        )
        try:
            payload = _get_json_with_retry(http, detail_url, timeout=timeout)
            article = payload.get("article") if payload else None
            if article and not article.get("draft") and article.get("body"):
                seen_ids.add(article_id)
                collected.append(article)
        except requests.RequestException as exc:
            logger.warning("Could not fetch priority article %s: %s", article_id, exc)

    return collected


def scrape_articles_to_dir(
    output_dir: Path,
    base_url: str,
    locale: str = "en-us",
    max_articles: int = 40,
    priority_article_ids: Iterable[int] = (),
    session: requests.Session | None = None,
) -> list[ScrapedArticle]:
    """Fetch articles, clean to Markdown, write `<slug>.md` files, and return metadata."""
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_articles = fetch_zendesk_articles(
        base_url=base_url,
        locale=locale,
        max_articles=max_articles,
        priority_article_ids=priority_article_ids,
        session=session,
    )

    used_filenames: set[str] = set()
    results: list[ScrapedArticle] = []

    for raw in raw_articles:
        article_id = int(raw["id"])
        title = raw["title"].strip()
        html_url = raw["html_url"].strip()
        updated_at = raw.get("updated_at", "").strip()
        slug = build_slug(title, html_url)

        filename = f"{slug}.md"
        if filename in used_filenames:
            filename = f"{slug}-{article_id}.md"
        used_filenames.add(filename)

        markdown = render_article_markdown(
            title=title,
            html_url=html_url,
            updated_at=updated_at,
            body_html=raw["body"],
        )
        content_hash = compute_content_hash(markdown)
        file_path = output_dir / filename
        file_path.write_text(markdown, encoding="utf-8")

        results.append(
            ScrapedArticle(
                article_id=article_id,
                title=title,
                slug=slug,
                filename=filename,
                html_url=html_url,
                updated_at=updated_at,
                markdown=markdown,
                content_hash=content_hash,
                file_path=file_path,
            )
        )

    logger.info("Scraped and saved %d Markdown articles to %s", len(results), output_dir)
    return results

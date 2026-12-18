"""Central configuration and verbatim assistant prompt."""

from dataclasses import dataclass, field
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - fallback when python-dotenv is absent
    load_dotenv = None


SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""

PRIORITY_ARTICLE_IDS = (
    360051014713,  # How to Use YouTube with OptiSigns
    48626115821459,  # How to Use the YouTube Dashboard App
    360060202914,  # How to use YouTube Channel with OptiSigns
)


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    if load_dotenv is not None:
        load_dotenv(env_path, override=False)
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    root_dir: Path
    articles_dir: Path
    state_file: Path
    logs_dir: Path
    gemini_api_key: str
    file_search_store_name: str
    file_search_store_display_name: str
    gemini_model: str
    help_center_base_url: str
    help_center_locale: str
    max_articles: int
    chunk_max_tokens: int
    chunk_overlap_tokens: int
    priority_article_ids: tuple[int, ...] = field(default=PRIORITY_ARTICLE_IDS)


def load_settings(root_dir: Path | None = None) -> Settings:
    """Load settings from `.env` and process environment."""
    resolved_root = root_dir or Path(__file__).resolve().parent.parent
    _load_env_file(resolved_root / ".env")

    api_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or ""
    ).strip()

    return Settings(
        root_dir=resolved_root,
        articles_dir=resolved_root / "articles",
        state_file=resolved_root / "state" / "sync_state.json",
        logs_dir=resolved_root / "logs",
        gemini_api_key=api_key,
        file_search_store_name=os.getenv("FILE_SEARCH_STORE_NAME", "").strip(),
        file_search_store_display_name=os.getenv(
            "FILE_SEARCH_STORE_DISPLAY_NAME", "kb-support-assistant-store"
        ).strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip(),
        help_center_base_url=os.getenv(
            "HELP_CENTER_BASE_URL", "https://support.optisigns.com"
        ).rstrip("/"),
        help_center_locale=os.getenv("HELP_CENTER_LOCALE", "en-us").strip(),
        max_articles=int(os.getenv("MAX_ARTICLES", "40")),
        chunk_max_tokens=int(os.getenv("CHUNK_MAX_TOKENS", "400")),
        chunk_overlap_tokens=int(os.getenv("CHUNK_OVERLAP_TOKENS", "40")),
    )

"""Gemini File Search Store sync with delta detection and metadata reconciliation."""

from dataclasses import asdict, dataclass
import json
import logging
from pathlib import Path
import time
from typing import Any

from google import genai
from google.genai import types

from src.chunker import estimate_chunks
from src.scraper import ScrapedArticle

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DeltaItem:
    """Classification of a scraped article against the indexed store state."""

    action: str  # "added" | "updated" | "skipped"
    article: ScrapedArticle
    old_document_name: str | None = None


@dataclass(frozen=True)
class SyncSummary:
    """Counts and identifiers logged from a sync run."""

    store_name: str
    files_scraped: int
    files_uploaded: int
    added: int
    updated: int
    skipped: int
    chunks_embedded_this_run: int
    total_chunks_estimated: int
    errors: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_local_state(state_file: Path) -> dict[str, Any]:
    """Load persisted sync state JSON, or return an empty structure."""
    if not state_file.exists():
        return {"store_name": "", "articles": {}}
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("articles"), dict):
            return data
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Failed to read state file %s: %s", state_file, exc)
    return {"store_name": "", "articles": {}}


def save_local_state(state_file: Path, state: dict[str, Any]) -> None:
    """Persist sync state JSON atomically."""
    state_file.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = state_file.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")
    tmp_path.replace(state_file)


def ensure_file_search_store(
    client: Any,
    store_name: str = "",
    display_name: str = "kb-support-assistant-store",
) -> str:
    """Reuse an existing File Search Store or create one if absent."""
    if store_name:
        try:
            existing = client.file_search_stores.get(name=store_name)
            if existing and getattr(existing, "name", None):
                return existing.name
        except Exception as exc:
            logger.warning("Configured store %s not accessible (%s); looking up by display name.", store_name, exc)

    for store in client.file_search_stores.list():
        if getattr(store, "display_name", None) == display_name:
            logger.info("Found existing File Search Store: %s", store.name)
            return store.name

    created = client.file_search_stores.create(
        config={"display_name": display_name}
    )
    logger.info("Created new File Search Store: %s", created.name)
    return created.name


def _extract_metadata_map(doc: Any) -> dict[str, str]:
    meta: dict[str, str] = {}
    for item in getattr(doc, "custom_metadata", None) or []:
        key = getattr(item, "key", None)
        val = getattr(item, "string_value", None)
        if key and val is not None:
            meta[key] = str(val)
    return meta


def fetch_remote_index(client: Any, store_name: str) -> dict[str, dict[str, str]]:
    """Build `{article_id: {document_name, content_hash, ...}}` from remote store docs."""
    remote: dict[str, dict[str, str]] = {}
    try:
        for doc in client.file_search_stores.documents.list(parent=store_name):
            meta = _extract_metadata_map(doc)
            article_id = meta.get("article_id")
            if article_id:
                remote[article_id] = {
                    "document_name": doc.name,
                    "content_hash": meta.get("content_hash", ""),
                    "updated_at": meta.get("updated_at", ""),
                    "filename": meta.get("filename", getattr(doc, "display_name", "")),
                }
    except Exception as exc:
        logger.warning("Could not list remote documents for %s: %s", store_name, exc)
    return remote


def build_known_records(
    local_articles: dict[str, dict[str, Any]],
    remote_index: dict[str, dict[str, str]],
) -> dict[str, dict[str, Any]]:
    """Reconcile local state with remote store documents so ephemeral runs stay delta-safe."""
    if remote_index:
        reconciled: dict[str, dict[str, Any]] = {}
        for article_id, remote_info in remote_index.items():
            merged = dict(local_articles.get(article_id, {}))
            merged.update(remote_info)
            reconciled[article_id] = merged
        return reconciled
    return dict(local_articles)


def compute_delta(
    articles: list[ScrapedArticle],
    known_records: dict[str, dict[str, Any]],
) -> list[DeltaItem]:
    """Classify each scraped article as added, updated, or skipped."""
    plan: list[DeltaItem] = []
    for article in articles:
        key = str(article.article_id)
        existing = known_records.get(key)
        if not existing:
            plan.append(DeltaItem(action="added", article=article))
        elif existing.get("content_hash") != article.content_hash:
            plan.append(
                DeltaItem(
                    action="updated",
                    article=article,
                    old_document_name=existing.get("document_name"),
                )
            )
        else:
            plan.append(
                DeltaItem(
                    action="skipped",
                    article=article,
                    old_document_name=existing.get("document_name"),
                )
            )
    return plan


def _poll_operation(client: Any, operation: Any, timeout_sec: int = 120) -> Any:
    deadline = time.monotonic() + timeout_sec
    while not getattr(operation, "done", False):
        if time.monotonic() > deadline:
            raise TimeoutError(f"Timed out waiting for operation {getattr(operation, 'name', '')}")
        time.sleep(2)
        operation = client.operations.get(operation)
    if getattr(operation, "error", None):
        raise RuntimeError(f"Gemini upload operation failed: {operation.error}")
    return operation


def _upload_single_article(
    client: Any,
    store_name: str,
    article: ScrapedArticle,
    chunk_max_tokens: int,
    chunk_overlap_tokens: int,
) -> str:
    if not article.file_path or not article.file_path.exists():
        raise FileNotFoundError(f"Missing markdown file for {article.slug}: {article.file_path}")

    config = types.UploadToFileSearchStoreConfig(
        display_name=article.filename,
        mime_type="text/markdown",
        chunking_config=types.ChunkingConfig(
            white_space_config=types.WhiteSpaceConfig(
                max_tokens_per_chunk=chunk_max_tokens,
                max_overlap_tokens=chunk_overlap_tokens,
            )
        ),
        custom_metadata=[
            types.CustomMetadata(key="article_id", string_value=str(article.article_id)),
            types.CustomMetadata(key="content_hash", string_value=article.content_hash),
            types.CustomMetadata(key="updated_at", string_value=article.updated_at),
            types.CustomMetadata(key="article_url", string_value=article.html_url),
            types.CustomMetadata(key="filename", string_value=article.filename),
        ],
    )

    operation = client.file_search_stores.upload_to_file_search_store(
        file=str(article.file_path),
        file_search_store_name=store_name,
        config=config,
    )
    completed = _poll_operation(client, operation)
    response = getattr(completed, "response", None)
    document_name = getattr(response, "document_name", None) or ""
    return document_name


def _delete_document_safely(client: Any, document_name: str | None) -> None:
    if not document_name:
        return
    try:
        client.file_search_stores.documents.delete(
            name=document_name,
            config={"force": True},
        )
        logger.info("Deleted outdated document: %s", document_name)
    except Exception as exc:
        logger.warning("Could not delete old document %s (continuing): %s", document_name, exc)


def sync_articles_to_gemini(
    articles: list[ScrapedArticle],
    api_key: str,
    state_file: Path,
    store_name: str = "",
    store_display_name: str = "kb-support-assistant-store",
    chunk_max_tokens: int = 400,
    chunk_overlap_tokens: int = 40,
    dry_run: bool = False,
    client: Any | None = None,
) -> SyncSummary:
    """Sync scraped Markdown articles to Gemini File Search Store using delta detection."""
    local_state = load_local_state(state_file)
    resolved_store_name = store_name or local_state.get("store_name", "")

    if dry_run:
        known = dict(local_state.get("articles", {}))
        plan = compute_delta(articles, known)
        added_count = sum(1 for item in plan if item.action == "added")
        updated_count = sum(1 for item in plan if item.action == "updated")
        skipped_count = sum(1 for item in plan if item.action == "skipped")
        chunks_this_run = sum(
            estimate_chunks(item.article.markdown, chunk_max_tokens, chunk_overlap_tokens).estimated_chunks
            for item in plan
            if item.action in ("added", "updated")
        )
        total_chunks = sum(
            estimate_chunks(item.article.markdown, chunk_max_tokens, chunk_overlap_tokens).estimated_chunks
            for item in plan
        )
        return SyncSummary(
            store_name=resolved_store_name or "(dry-run)",
            files_scraped=len(articles),
            files_uploaded=0,
            added=added_count,
            updated=updated_count,
            skipped=skipped_count,
            chunks_embedded_this_run=chunks_this_run,
            total_chunks_estimated=total_chunks,
            errors=[],
        )

    if client is None:
        if not api_key:
            raise ValueError("Missing GEMINI_API_KEY (or API_KEY) environment variable.")
        client = genai.Client(api_key=api_key)

    resolved_store_name = ensure_file_search_store(
        client=client,
        store_name=resolved_store_name,
        display_name=store_display_name,
    )
    remote_index = fetch_remote_index(client, resolved_store_name)
    known = build_known_records(local_state.get("articles", {}), remote_index)
    plan = compute_delta(articles, known)

    added_count = 0
    updated_count = 0
    skipped_count = 0
    chunks_this_run = 0
    total_chunks = 0
    errors: list[str] = []
    updated_articles_state: dict[str, Any] = dict(known)

    for item in plan:
        stats = estimate_chunks(
            item.article.markdown,
            max_tokens_per_chunk=chunk_max_tokens,
            max_overlap_tokens=chunk_overlap_tokens,
        )
        total_chunks += stats.estimated_chunks
        aid = str(item.article.article_id)

        if item.action == "skipped":
            skipped_count += 1
            updated_articles_state[aid] = {
                **updated_articles_state.get(aid, {}),
                "filename": item.article.filename,
                "title": item.article.title,
                "html_url": item.article.html_url,
                "updated_at": item.article.updated_at,
                "content_hash": item.article.content_hash,
                "token_count": stats.token_count,
                "estimated_chunks": stats.estimated_chunks,
            }
            continue

        try:
            if item.action == "updated":
                _delete_document_safely(client, item.old_document_name)

            doc_name = _upload_single_article(
                client=client,
                store_name=resolved_store_name,
                article=item.article,
                chunk_max_tokens=chunk_max_tokens,
                chunk_overlap_tokens=chunk_overlap_tokens,
            )
            chunks_this_run += stats.estimated_chunks
            if item.action == "added":
                added_count += 1
            else:
                updated_count += 1

            updated_articles_state[aid] = {
                "filename": item.article.filename,
                "title": item.article.title,
                "html_url": item.article.html_url,
                "updated_at": item.article.updated_at,
                "content_hash": item.article.content_hash,
                "document_name": doc_name,
                "token_count": stats.token_count,
                "estimated_chunks": stats.estimated_chunks,
            }
            logger.info(
                "[%s] %s (%d tokens, ~%d chunks) -> %s",
                item.action.upper(),
                item.article.filename,
                stats.token_count,
                stats.estimated_chunks,
                doc_name,
            )
        except Exception as exc:
            msg = f"{item.article.filename} ({item.action}): {exc}"
            logger.error("Failed syncing %s", msg)
            errors.append(msg)

    new_state = {
        "store_name": resolved_store_name,
        "articles": updated_articles_state,
    }
    save_local_state(state_file, new_state)

    return SyncSummary(
        store_name=resolved_store_name,
        files_scraped=len(articles),
        files_uploaded=added_count + updated_count,
        added=added_count,
        updated=updated_count,
        skipped=skipped_count,
        chunks_embedded_this_run=chunks_this_run,
        total_chunks_estimated=total_chunks,
        errors=errors,
    )

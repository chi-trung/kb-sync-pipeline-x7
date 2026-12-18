"""Unit tests for chunk estimation, delta detection, and mocked Gemini sync."""

from types import SimpleNamespace

from src.chunker import estimate_chunks
from src.scraper import ScrapedArticle, compute_content_hash
from src.uploader import build_known_records, compute_delta, sync_articles_to_gemini


def _make_article(tmp_path, article_id: int, slug: str, body: str) -> ScrapedArticle:
    md = f"# {slug}\n\nArticle URL: https://example.com/{article_id}\n\n{body}\n"
    path = tmp_path / f"{slug}.md"
    path.write_text(md, encoding="utf-8")
    return ScrapedArticle(
        article_id=article_id,
        title=slug,
        slug=slug,
        filename=f"{slug}.md",
        html_url=f"https://example.com/{article_id}",
        updated_at="2026-12-18T00:00:00Z",
        markdown=md,
        content_hash=compute_content_hash(md),
        file_path=path,
    )


class _FakeDocumentsAPI:
    def __init__(self, initial_docs=None):
        self.docs = list(initial_docs or [])
        self.deleted: list[str] = []

    def list(self, parent: str):
        return list(self.docs)

    def delete(self, name: str, config=None):
        self.deleted.append(name)
        self.docs = [d for d in self.docs if d.name != name]


class _FakeStoresAPI:
    def __init__(self, store_name="fileSearchStores/test-store", initial_docs=None):
        self.store_name = store_name
        self.documents = _FakeDocumentsAPI(initial_docs)
        self.uploaded: list[dict] = []
        self._counter = 0

    def get(self, name: str):
        if name == self.store_name:
            return SimpleNamespace(name=self.store_name, display_name="kb-store")
        raise RuntimeError("not found")

    def list(self):
        return [SimpleNamespace(name=self.store_name, display_name="kb-store")]

    def create(self, config):
        return SimpleNamespace(name=self.store_name, display_name=config["display_name"])

    def upload_to_file_search_store(self, file, file_search_store_name, config):
        self._counter += 1
        doc_name = f"{file_search_store_name}/documents/doc-{self._counter}"
        self.uploaded.append({"file": file, "store": file_search_store_name, "config": config})
        self.documents.docs.append(
            SimpleNamespace(
                name=doc_name,
                display_name=config.display_name,
                custom_metadata=config.custom_metadata,
            )
        )
        return SimpleNamespace(
            done=True,
            error=None,
            response=SimpleNamespace(document_name=doc_name),
        )


class _FakeGenAIClient:
    def __init__(self, initial_docs=None):
        self.file_search_stores = _FakeStoresAPI(initial_docs=initial_docs)


def test_estimate_chunks_scales_with_overlap():
    short_stats = estimate_chunks("hello world", max_tokens_per_chunk=400, max_overlap_tokens=40)
    assert short_stats.estimated_chunks == 1

    long_text = " ".join(["token"] * 900)
    long_stats = estimate_chunks(long_text, max_tokens_per_chunk=400, max_overlap_tokens=40)
    assert long_stats.token_count >= 900
    assert long_stats.estimated_chunks >= 3


def test_compute_delta_identifies_added_updated_and_skipped(tmp_path):
    a1 = _make_article(tmp_path, 1, "one", "content one")
    a2 = _make_article(tmp_path, 2, "two", "content two updated")
    a3 = _make_article(tmp_path, 3, "three", "content three new")

    known = {
        "1": {"content_hash": a1.content_hash, "document_name": "doc-1"},
        "2": {"content_hash": "outdated-hash", "document_name": "doc-2"},
    }
    plan = compute_delta([a1, a2, a3], known)
    actions = {item.article.article_id: item for item in plan}

    assert actions[1].action == "skipped"
    assert actions[2].action == "updated"
    assert actions[2].old_document_name == "doc-2"
    assert actions[3].action == "added"


def test_sync_reconciles_remote_metadata_and_deletes_updated_docs(tmp_path):
    a1 = _make_article(tmp_path, 1, "one", "unchanged")
    a2 = _make_article(tmp_path, 2, "two", "new body")

    existing_remote_docs = [
        SimpleNamespace(
            name="fileSearchStores/test-store/documents/old-1",
            display_name="one.md",
            custom_metadata=[
                SimpleNamespace(key="article_id", string_value="1"),
                SimpleNamespace(key="content_hash", string_value=a1.content_hash),
            ],
        ),
        SimpleNamespace(
            name="fileSearchStores/test-store/documents/old-2",
            display_name="two.md",
            custom_metadata=[
                SimpleNamespace(key="article_id", string_value="2"),
                SimpleNamespace(key="content_hash", string_value="stale-hash"),
            ],
        ),
    ]
    fake_client = _FakeGenAIClient(initial_docs=existing_remote_docs)
    state_file = tmp_path / "state" / "sync_state.json"

    # Even with no local state_file, remote metadata prevents re-uploading unchanged article 1.
    summary = sync_articles_to_gemini(
        articles=[a1, a2],
        api_key="dummy",
        state_file=state_file,
        store_name="fileSearchStores/test-store",
        client=fake_client,
    )

    assert summary.added == 0
    assert summary.updated == 1
    assert summary.skipped == 1
    assert summary.files_uploaded == 1
    assert fake_client.file_search_stores.documents.deleted == [
        "fileSearchStores/test-store/documents/old-2"
    ]
    assert state_file.exists()


def test_build_known_records_falls_back_to_local_when_remote_empty():
    local = {"1": {"content_hash": "abc", "document_name": "doc-1"}}
    assert build_known_records(local, {}) == local

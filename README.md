# KB Support Sync & Assistant

[![CI](https://github.com/chi-trung/kb-sync-pipeline-x7/actions/workflows/ci.yml/badge.svg)](https://github.com/chi-trung/kb-sync-pipeline-x7/actions/workflows/ci.yml)
[![Daily Knowledge Base Sync](https://github.com/chi-trung/kb-sync-pipeline-x7/actions/workflows/daily-sync.yml/badge.svg)](https://github.com/chi-trung/kb-sync-pipeline-x7/actions/workflows/daily-sync.yml)

Automated Zendesk Help Center scraper, Markdown normalizer, and daily delta sync pipeline to a **Google Gemini File Search Store**.

## 1. Setup

### Prerequisites
- Python 3.12+ (or Docker)
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### Install & Configure
```bash
pip install -r requirements.txt
cp .env.sample .env
# Edit .env and set GEMINI_API_KEY=...
```

### Chunking & Metadata Strategy
- **API Ingestion**: Files are uploaded programmatically via `google-genai` (`client.file_search_stores.upload_to_file_search_store`) with `white_space_config`:
  - `max_tokens_per_chunk=400`, `max_overlap_tokens=40` (keeps multi-step guide sections intact while preserving context across boundaries).
- **Chunk Logging**: Gemini File Search performs server-side chunking without returning chunk counts in the upload operation response, so `src/chunker.py` estimates embedded chunks locally using `tiktoken` (`cl100k_base`) with the exact same `400` / `40` token stride.
- **Citations & Delta State**: Each `<slug>.md` begins with `Article URL: <html_url>` and is indexed with SHA-256 `content_hash` + `article_id` in both `state/sync_state.json` and Gemini `custom_metadata`. Updated articles delete the previous remote document before re-uploading to prevent duplicates.

### Assistant System Prompt (Verbatim)
Use the following system instruction in Google AI Studio (or via `python main.py --ask`):
```text
You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.
```

## 2. How to Run Locally

```bash
# Run unit tests
pytest -v

# Dry-run (scrape + delta calculation, no API upload)
python main.py --dry-run

# Full sync (scrape -> delta detect -> upload to Gemini File Search -> exit 0)
python main.py

# Quick CLI sanity check against the uploaded File Search store
python main.py --ask "How do I add a YouTube video?"
```

### Docker
```bash
docker build -t kb-sync-job .
docker run --rm -e API_KEY=your_gemini_api_key_here kb-sync-job main.py
```
`ENTRYPOINT ["python"]` and `CMD ["main.py"]` execute the full sync once and exit with status `0`.

## 3. Daily Job Logs

Scheduled daily at `02:00 UTC` via [`.github/workflows/daily-sync.yml`](.github/workflows/daily-sync.yml). Each run commits updated `articles/`, `state/sync_state.json`, and run logs back to the repository and uploads a workflow artifact:
- Latest run summary JSON: [`logs/last_run.json`](logs/last_run.json)
- Latest run history line log: [`logs/last_run.log`](logs/last_run.log)
- GitHub Actions workflow runs: [Daily Knowledge Base Sync](https://github.com/chi-trung/kb-sync-pipeline-x7/actions) (verified run: [#50302615696](https://github.com/chi-trung/kb-sync-pipeline-x7/actions/runs/50302615696))

## 4. Assistant Sanity Check Screenshot

Test query: **"How do I add a YouTube video?"**

![Assistant answering with cited Article URLs](docs/assistant-screenshot.png)

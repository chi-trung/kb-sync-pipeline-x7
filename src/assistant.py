"""Query helper for the OptiBot mini-clone using Gemini File Search."""

from google import genai
from google.genai import types

from src.config import SYSTEM_PROMPT, load_settings
from src.uploader import ensure_file_search_store, load_local_state


def ask_assistant(question: str, store_name: str | None = None) -> str:
    """Ask a question grounded in the Gemini File Search Store."""
    settings = load_settings()
    if not settings.gemini_api_key:
        raise ValueError("Missing GEMINI_API_KEY (or API_KEY) environment variable.")

    client = genai.Client(api_key=settings.gemini_api_key)
    local_state = load_local_state(settings.state_file)
    resolved_store = store_name or settings.file_search_store_name or local_state.get("store_name", "")
    resolved_store = ensure_file_search_store(
        client=client,
        store_name=resolved_store,
        display_name=settings.file_search_store_display_name,
    )

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            tools=[
                types.Tool(
                    file_search=types.FileSearch(
                        file_search_store_names=[resolved_store],
                        top_k=5,
                    )
                )
            ],
        ),
    )
    return response.text or ""


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]).strip() or "How do I add a YouTube video?"
    print(ask_assistant(query))

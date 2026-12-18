"""Token counting and chunk estimation aligned with Gemini File Search settings."""

from dataclasses import dataclass
import math

import tiktoken

_ENCODING = tiktoken.get_encoding("cl100k_base")


@dataclass(frozen=True)
class ChunkStats:
    """Token and estimated chunk counts for a single document."""

    token_count: int
    estimated_chunks: int


def count_tokens(text: str) -> int:
    """Count tokens using cl100k_base encoding."""
    if not text:
        return 0
    return len(_ENCODING.encode(text))


def estimate_chunks(
    text: str,
    max_tokens_per_chunk: int = 400,
    max_overlap_tokens: int = 40,
) -> ChunkStats:
    """Estimate chunk count matching white_space_config(max_tokens, overlap)."""
    if max_tokens_per_chunk <= 0:
        raise ValueError("max_tokens_per_chunk must be positive")
    if max_overlap_tokens < 0 or max_overlap_tokens >= max_tokens_per_chunk:
        raise ValueError("max_overlap_tokens must be >= 0 and < max_tokens_per_chunk")

    token_count = count_tokens(text)
    if token_count == 0:
        return ChunkStats(token_count=0, estimated_chunks=0)
    if token_count <= max_tokens_per_chunk:
        return ChunkStats(token_count=token_count, estimated_chunks=1)

    stride = max_tokens_per_chunk - max_overlap_tokens
    chunks = 1 + math.ceil((token_count - max_tokens_per_chunk) / stride)
    return ChunkStats(token_count=token_count, estimated_chunks=chunks)

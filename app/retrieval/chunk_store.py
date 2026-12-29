import json
from pathlib import Path

CHUNKS_PATH = Path("data/chunks.jsonl")

_chunks_cache = None


def load_chunks():
    """Load chunks from data/chunks.jsonl once and cache in memory."""
    global _chunks_cache
    if _chunks_cache is not None:
        return _chunks_cache

    chunks = []
    with CHUNKS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    _chunks_cache = chunks
    return chunks
from rank_bm25 import BM25Okapi
from app.retrieval.chunk_store import load_chunks

_bm25 = None
_chunks = None


def _tokenize(text: str):
    return text.lower().split()


def _build_index():
    global _bm25, _chunks
    if _bm25 is not None:
        return
    _chunks = load_chunks()
    corpus = [_tokenize(c["text"]) for c in _chunks]
    _bm25 = BM25Okapi(corpus)


def bm25_search(query: str, k: int = 10):
    """Return list of {chunk_id, text, title, doc_id, score}."""
    _build_index()
    tokens = _tokenize(query)
    scores = _bm25.get_scores(tokens)

    ranked = sorted(
        zip(_chunks, scores),
        key=lambda x: x[1],
        reverse=True,
    )[:k]

    return [
        {
            "chunk_id": c["chunk_id"],
            "doc_id": c["doc_id"],
            "title": c["title"],
            "text": c["text"],
            "score": float(s),
        }
        for c, s in ranked
    ]
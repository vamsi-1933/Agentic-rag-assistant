import numpy as np
from model2vec import StaticModel
from app.retrieval.chunk_store import load_chunks

_model = None
_embeddings = None
_chunks = None


def _init():
    global _model, _embeddings, _chunks
    if _embeddings is not None:
        return

    _chunks = load_chunks()
    _model = StaticModel.from_pretrained("minishlab/potion-base-8M")

    texts = [c["text"] for c in _chunks]
    _embeddings = np.array(_model.encode(texts), dtype=np.float32)
    # normalize for cosine similarity
    norms = np.linalg.norm(_embeddings, axis=1, keepdims=True)
    _embeddings = _embeddings / np.clip(norms, 1e-8, None)


def chroma_search(query: str, k: int = 10):
    """Kept function name for compatibility with hybrid.py."""
    _init()
    q = np.array(_model.encode([query])[0], dtype=np.float32)
    q = q / max(np.linalg.norm(q), 1e-8)
    scores = _embeddings @ q

    idx = np.argsort(scores)[::-1][:k]
    out = []
    for i in idx:
        c = _chunks[i]
        out.append({
            "chunk_id": c["chunk_id"],
            "doc_id": c["doc_id"],
            "title": c["title"],
            "text": c["text"],
            "score": float(scores[i]),
        })
    return out
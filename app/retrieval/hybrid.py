from functools import lru_cache
from sentence_transformers import CrossEncoder
from app.retrieval.bm25_index import bm25_search
from app.retrieval.chroma_index import chroma_search

RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
RRF_K = 60


@lru_cache(maxsize=1)
def _get_reranker():
    return CrossEncoder(RERANK_MODEL)


def _rrf_fuse(lists, k=RRF_K):
    """lists: list of ranked lists of dicts with 'chunk_id'. Returns fused list."""
    scores = {}
    store = {}

    for lst in lists:
        for rank, item in enumerate(lst, start=1):
            cid = item["chunk_id"]
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
            if cid not in store:
                store[cid] = item

    fused = []
    for cid, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        item = dict(store[cid])
        item["rrf_score"] = float(score)
        fused.append(item)
    return fused


def _rerank(query: str, candidates):
    reranker = _get_reranker()
    pairs = [(query, c["text"]) for c in candidates]
    scores = reranker.predict(pairs)

    for c, s in zip(candidates, scores):
        c["rerank_score"] = float(s)

    candidates = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
    return candidates


def hybrid_retrieve(query: str, top_k: int = 5):
    """Full hybrid retrieval: BM25 + dense + RRF + cross-encoder rerank."""
    bm25_hits = bm25_search(query, k=10)
    dense_hits = chroma_search(query, k=10)
    fused = _rrf_fuse([bm25_hits, dense_hits])[:20]
    reranked = _rerank(query, fused)
    return reranked[:top_k]
import gc
import os
from functools import lru_cache
from app.retrieval.bm25_index import bm25_search
from app.retrieval.chroma_index import chroma_search

RRF_K = 60
DISABLE_RERANK = os.getenv("DISABLE_RERANK", "true").lower() == "true"

if not DISABLE_RERANK:
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
    @lru_cache(maxsize=1)
    def _get_reranker():
        return TextCrossEncoder(model_name=RERANK_MODEL)
else:
    def _get_reranker():
        return None


def _rrf_fuse(lists, k=RRF_K):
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
    if DISABLE_RERANK:
        for c in candidates:
            c["rerank_score"] = c.get("rrf_score", 0.0)
        return sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)

    reranker = _get_reranker()
    scores = list(reranker.rerank(query, [c["text"] for c in candidates]))
    for c, s in zip(candidates, scores):
        c["rerank_score"] = float(s)
    candidates = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
    del reranker
    _get_reranker.cache_clear()
    gc.collect()
    return candidates


def hybrid_retrieve(query: str, top_k: int = 5):
    bm25_hits = bm25_search(query, k=10)
    dense_hits = chroma_search(query, k=10)
    fused = _rrf_fuse([bm25_hits, dense_hits])[:20]
    reranked = _rerank(query, fused)
    return reranked[:top_k]
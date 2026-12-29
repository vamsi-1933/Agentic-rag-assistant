import time
from app.agents.state import RAGState
from app.retrieval.hybrid import hybrid_retrieve


def retriever_node(state: RAGState) -> RAGState:
    queries = state.get("sub_queries") or [state["question"]]
    seen = {}
    start = time.perf_counter()

    for q in queries:
        hits = hybrid_retrieve(q, top_k=5)
        for h in hits:
            cid = h["chunk_id"]
            if cid not in seen or h.get("rerank_score", 0) > seen[cid].get("rerank_score", 0):
                seen[cid] = h

    chunks = sorted(
        seen.values(),
        key=lambda x: x.get("rerank_score", 0),
        reverse=True,
    )[:8]

    elapsed_ms = (time.perf_counter() - start) * 1000
    state["retrieved"] = chunks
    state.setdefault("trace", []).append({
        "step": "retriever",
        "queries": queries,
        "top_chunks": [c["chunk_id"] for c in chunks],
        "latency_ms": round(elapsed_ms, 2),
    })
    return state
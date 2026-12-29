import time
from app.agents.llm import call_llm
from app.agents.state import RAGState

SYSTEM = (
    "You are a search query rewriter. Rewrite the user's question into one "
    "better search query. Output ONLY the rewritten query, nothing else."
)


def rewriter_node(state: RAGState) -> RAGState:
    question = state["question"]
    new_q, latency = call_llm(SYSTEM, question)
    new_q = new_q.strip().splitlines()[0] if new_q else question

    state["sub_queries"] = [new_q]
    state["rewrite_count"] = state.get("rewrite_count", 0) + 1
    state.setdefault("trace", []).append({
        "step": "rewriter",
        "new_query": new_q,
        "rewrite_count": state["rewrite_count"],
        "latency_ms": round(latency, 2),
    })
    return state
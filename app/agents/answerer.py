import time
from app.agents.llm import call_llm
from app.agents.state import RAGState

SYSTEM = (
    "You are a precise research assistant. Answer using ONLY the provided "
    "context chunks. Every claim must be followed by an inline citation like "
    "[chunk_id]. If the context is insufficient, say so explicitly."
)


def answerer_node(state: RAGState) -> RAGState:
    question = state["question"]
    chunks = state.get("retrieved", [])

    context = "\n".join(
        f"[{c['chunk_id']}] {c['title']}\n{c['text']}\n" for c in chunks
    )
    user_msg = f"Context:\n{context}\n\nQuestion: {question}"

    answer, latency = call_llm(SYSTEM, user_msg)

    state["answer"] = answer
    state["citations"] = [c["chunk_id"] for c in chunks]
    state.setdefault("trace", []).append({
        "step": "answerer",
        "model": "gemini",
        "answer": answer,
        "citations": state["citations"],
        "latency_ms": round(latency, 2),
    })
    return state
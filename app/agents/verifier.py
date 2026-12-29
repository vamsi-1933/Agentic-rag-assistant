import time
from app.agents.llm import call_llm
from app.agents.state import RAGState

SYSTEM = (
    "You are a claim verifier. Given an answer and its cited chunks, decide "
    "if every claim in the answer is supported by the cited context. Return "
    "ONLY 'SUPPORTED' or 'UNSUPPORTED'."
)


def verifier_node(state: RAGState) -> RAGState:
    answer = state.get("answer", "")
    chunks = state.get("retrieved", [])

    context = "\n".join(
        f"[{c['chunk_id']}] {c['text']}" for c in chunks
    )
    user_msg = f"Answer:\n{answer}\n\nCited context:\n{context}"

    verdict, latency = call_llm(SYSTEM, user_msg)
    verified = verdict.strip().upper().startswith("SUPPORTED")

    state["verified"] = verified
    state.setdefault("trace", []).append({
        "step": "verifier",
        "verdict": verdict.strip(),
        "verified": verified,
        "latency_ms": round(latency, 2),
    })
    return state
import time
import litellm
from app.config import settings
from app.retrieval.hybrid import hybrid_retrieve

litellm.drop_params = True

SYSTEM_PROMPT = (
    "You are a precise research assistant. Answer the question using ONLY "
    "the provided context chunks. Every claim must be followed by an inline "
    "citation in the form [chunk_id]. If the context does not contain enough "
    "information, say so explicitly instead of guessing."
)


def _build_context(chunks: list[dict]) -> str:
    lines = []
    for c in chunks:
        lines.append(f"[{c['chunk_id']}] {c['title']}\n{c['text']}\n")
    return "\n".join(lines)


def _call_llm(question: str, chunks: list[dict]) -> tuple[str, float]:
    context = _build_context(chunks)
    user_msg = f"Context:\n{context}\n\nQuestion: {question}"

    start = time.perf_counter()
    resp = litellm.completion(
        model=settings.CHEAP_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        api_key=settings.GEMINI_API_KEY,
        timeout=30,
    )
    elapsed_ms = (time.perf_counter() - start) * 1000

    text = resp.choices[0].message.content or ""
    return text.strip(), elapsed_ms


def basic_rag(question: str, top_k: int = 5) -> dict:
    """
    Retrieve → generate → return answer + citations + chunks.
    """
    start = time.perf_counter()
    chunks = hybrid_retrieve(question, top_k=top_k)

    if not chunks:
        return {
            "answer": "No relevant context found.",
            "citations": [],
            "retrieved_chunks": [],
            "latency_ms": (time.perf_counter() - start) * 1000,
        }

    answer, _ = _call_llm(question, chunks)

    citations = [
        {
            "chunk_id": c["chunk_id"],
            "title": c["title"],
            "doc_id": c["doc_id"],
        }
        for c in chunks
    ]

    return {
        "answer": answer,
        "citations": citations,
        "retrieved_chunks": chunks,
        "latency_ms": (time.perf_counter() - start) * 1000,
    }
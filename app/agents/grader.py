import json
import re
import time
from app.agents.llm import call_llm
from app.agents.state import RAGState

SYSTEM = (
    "You are a relevance grader. Given a question and several chunks, output "
    "a JSON array of numbers between 0 and 1, one per chunk, in the same order. "
    "Return ONLY the JSON array."
)

THRESHOLD = 0.6
MAX_REWRITES = 2


def _parse_scores(text: str, n: int) -> list[float]:
    start = text.find("[")
    end = text.rfind("]") + 1
    if start == -1 or end == 0:
        return [0.0] * n
    try:
        arr = json.loads(text[start:end])
        return [max(0.0, min(1.0, float(x))) for x in arr][:n] + [0.0] * max(0, n - len(arr))
    except Exception:
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]
        return [max(0.0, min(1.0, x)) for x in nums][:n] + [0.0] * max(0, n - len(nums))


def grader_node(state: RAGState) -> RAGState:
    question = state["question"]
    chunks = state.get("retrieved", [])[:5]
    if not chunks:
        state["grader_scores"] = []
        state["decision"] = "retry"
        return state

    blocks = "\n\n".join(
        f"Chunk {i}:\n{c['text']}" for i, c in enumerate(chunks)
    )
    user_msg = f"Question: {question}\n\n{blocks}"

    raw, latency = call_llm(SYSTEM, user_msg)
    scores = _parse_scores(raw, len(chunks))
    avg = sum(scores) / len(scores)

    passed = avg >= THRESHOLD or state.get("rewrite_count", 0) >= MAX_REWRITES
    state["grader_scores"] = scores
    state["decision"] = "pass" if passed else "retry"
    state.setdefault("trace", []).append({
        "step": "grader",
        "scores": [round(s, 3) for s in scores],
        "average": round(avg, 3),
        "decision": state["decision"],
        "latency_ms": round(latency, 2),
    })
    return state
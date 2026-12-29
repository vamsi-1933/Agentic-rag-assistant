import json
import time
from app.agents.llm import call_llm
from app.agents.state import RAGState

SYSTEM = (
    "You are a query planner. Break the user's question into 1 to 3 concise "
    "search queries. Return ONLY a JSON array of strings. No explanation."
)


def planner_node(state: RAGState) -> RAGState:
    question = state["question"]
    raw, latency = call_llm(SYSTEM, question)
    try:
        start = raw.find("[")
        end = raw.rfind("]") + 1
        queries = json.loads(raw[start:end])
        if not isinstance(queries, list) or not queries:
            raise ValueError
    except Exception:
        queries = [question]

    state["sub_queries"] = [str(q) for q in queries][:3]
    state.setdefault("trace", []).append({
        "step": "planner",
        "sub_queries": state["sub_queries"],
        "latency_ms": round(latency, 2),
    })
    return state
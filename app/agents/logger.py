from datetime import datetime, timezone
from app.db import get_mongo_db


async def log_trace(trace_id: str, question: str, state: dict, latency_ms: float):
    db = get_mongo_db()
    doc = {
        "trace_id": trace_id,
        "question": question,
        "events": state.get("trace", []),
        "final_answer": state.get("answer", ""),
        "citations": state.get("citations", []),
        "verified": state.get("verified", False),
        "latency_ms": latency_ms,
        "timestamp": datetime.now(timezone.utc),
    }
    await db.rag_traces.insert_one(doc)
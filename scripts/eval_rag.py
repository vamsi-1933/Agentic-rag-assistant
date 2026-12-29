import sys
import json
import time
import asyncio
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.agents.graph import build_graph
from app.agents.llm import call_llm
from app.db import init_db, close_db, get_mongo_db
from datetime import datetime, timezone

EVAL_PATH = Path("data/eval_set.json")
OUT_PATH = Path("data/eval_report.json")

JUDGE_SYSTEM_FAITH = (
    "You are a faithfulness judge. Given an answer and its cited context, "
    "output a number between 0 and 1 indicating what fraction of claims are "
    "supported. Output ONLY the number."
)
JUDGE_SYSTEM_REL = (
    "You are an answer relevancy judge. Given a question and an answer, "
    "output a number between 0 and 1 indicating how well the answer addresses "
    "the question. Output ONLY the number."
)


def parse_number(text: str) -> float:
    import re
    m = re.search(r"(\d+(?:\.\d+)?)", text)
    if not m:
        return 0.0
    return max(0.0, min(1.0, float(m.group(1))))


def judge(system: str, user: str) -> float:
    text, _ = call_llm(system, user)
    return parse_number(text)


async def run_eval():
    with EVAL_PATH.open("r", encoding="utf-8") as f:
        items = json.load(f)

    graph = build_graph()
    results = []

    recall_hits = 0
    faith_sum = 0.0
    rel_sum = 0.0
    cit_hits = 0
    cit_total = 0
    latencies = []

    for item in items:
        question = item["question"]
        gold_chunks = set(item.get("gold_chunks", []))

        start = time.perf_counter()
        state = graph.invoke({"question": question, "rewrite_count": 0})
        latency_ms = (time.perf_counter() - start) * 1000

        retrieved_ids = [c["chunk_id"] for c in state.get("retrieved", [])[:5]]
        recall = 1.0 if (gold_chunks & set(retrieved_ids)) else 0.0
        recall_hits += int(recall)

        answer = state.get("answer", "")
        citations = state.get("citations", [])
        retrieved_text = "\n".join(
            f"[{c['chunk_id']}] {c['text']}" for c in state.get("retrieved", [])
        )

        faith = judge(
            JUDGE_SYSTEM_FAITH,
            f"Answer:\n{answer}\n\nCited context:\n{retrieved_text}",
        )
        rel = judge(
            JUDGE_SYSTEM_REL,
            f"Question:\n{question}\n\nAnswer:\n{answer}",
        )

        valid_citations = sum(1 for cid in citations if cid in retrieved_ids)
        cit_hits += valid_citations
        cit_total += len(citations)

        faith_sum += faith
        rel_sum += rel
        latencies.append(latency_ms)

        results.append({
            "question": question,
            "answer": answer,
            "citations": citations,
            "retrieved_top5": retrieved_ids,
            "recall": recall,
            "faithfulness": faith,
            "relevancy": rel,
            "latency_ms": round(latency_ms, 1),
        })

        print(
            f"[{len(results)}/{len(items)}] recall={recall:.0f} "
            f"faith={faith:.2f} rel={rel:.2f} lat={latency_ms:.0f}ms"
        )

    n = len(items)
    summary = {
        "num_questions": n,
        "recall_at_5": round(recall_hits / n, 4),
        "faithfulness": round(faith_sum / n, 4),
        "answer_relevancy": round(rel_sum / n, 4),
        "citation_validity": round(cit_hits / max(1, cit_total), 4),
        "avg_latency_ms": round(sum(latencies) / n, 1),
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps({"summary": summary, "results": results}, indent=2),
        encoding="utf-8",
    )

    await init_db()
    db = get_mongo_db()
    await db.rag_eval_reports.delete_many({})
    await db.rag_eval_reports.insert_one({
        "summary": summary,
        "timestamp": datetime.now(timezone.utc),
    })
    await close_db()

    print("\n=== EVAL SUMMARY ===")
    for k, v in summary.items():
        print(f"{k:20s}: {v}")


def main():
    asyncio.run(run_eval())


if __name__ == "__main__":
    main()
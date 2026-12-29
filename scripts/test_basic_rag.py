import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.rag_basic import basic_rag


def main():
    questions = [
        "How does Reciprocal Rank Fusion work?",
        "Why is BM25 still useful in hybrid retrieval?",
        "What is QLoRA and why does it reduce memory?",
    ]

    for q in questions:
        print("=" * 70)
        print("QUESTION:", q)
        result = basic_rag(q, top_k=5)
        print("\nANSWER:\n", result["answer"])
        print("\nCITATIONS:")
        for c in result["citations"]:
            print(f"  [{c['chunk_id']}] {c['title']} ({c['doc_id']})")
        print(f"\nLatency: {result['latency_ms']:.1f} ms")
        print("=" * 70)


if __name__ == "__main__":
    main()
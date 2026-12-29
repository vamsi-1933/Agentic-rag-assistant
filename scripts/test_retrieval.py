import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.retrieval.hybrid import hybrid_retrieve


def main():
    query = "How does Reciprocal Rank Fusion work?"
    results = hybrid_retrieve(query, top_k=5)

    print(f"\nQuery: {query}")
    print(f"Returned {len(results)} chunks\n")

    for i, r in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(f"chunk_id: {r['chunk_id']}  doc: {r['doc_id']}")
        print(f"title:    {r['title']}")
        print(f"rrf:      {r.get('rrf_score', 0):.4f}  rerank: {r.get('rerank_score', 0):.4f}")
        print(f"text:     {r['text'][:200].replace(chr(10), ' ')}...")
        print()


if __name__ == "__main__":
    main()
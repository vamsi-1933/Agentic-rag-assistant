import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.agents.graph import build_graph


def main():
    graph = build_graph()
    question = "How does Reciprocal Rank Fusion work and why is it used with BM25?"

    state = {"question": question, "rewrite_count": 0}
    result = graph.invoke(state)

    print("\nQUESTION:", question)
    print("\nFINAL ANSWER:\n", result.get("answer"))
    print("\nVERIFIED:", result.get("verified"))
    print("\nTRACE:")
    for e in result.get("trace", []):
        print(" ", e)


if __name__ == "__main__":
    main()
from langgraph.graph import StateGraph, END
from app.agents.state import RAGState
from app.agents.planner import planner_node
from app.agents.retriever import retriever_node
from app.agents.grader import grader_node
from app.agents.rewriter import rewriter_node
from app.agents.answerer import answerer_node
from app.agents.verifier import verifier_node


def build_graph():
    g = StateGraph(RAGState)

    g.add_node("planner", planner_node)
    g.add_node("retriever", retriever_node)
    g.add_node("grader", grader_node)
    g.add_node("rewriter", rewriter_node)
    g.add_node("answerer", answerer_node)
    g.add_node("verifier", verifier_node)

    g.set_entry_point("planner")
    g.add_edge("planner", "retriever")
    g.add_edge("retriever", "grader")

    g.add_conditional_edges(
        "grader",
        lambda s: "answerer" if s.get("decision") == "pass" else "rewriter",
        {"answerer": "answerer", "rewriter": "rewriter"},
    )
    g.add_edge("rewriter", "retriever")
    g.add_edge("answerer", "verifier")

    g.add_conditional_edges(
        "verifier",
        lambda s: END if s.get("verified") else ("rewriter" if s.get("rewrite_count", 0) < 2 else END),
        {"rewriter": "rewriter", END: END},
    )

    return g.compile()
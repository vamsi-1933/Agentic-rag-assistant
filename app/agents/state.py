from typing import TypedDict, List, Dict, Any


class RAGState(TypedDict, total=False):
    question: str
    sub_queries: List[str]
    retrieved: List[Dict[str, Any]]
    grader_scores: List[float]
    decision: str
    rewrite_count: int
    answer: str
    citations: List[str]
    verified: bool
    trace: List[Dict[str, Any]]
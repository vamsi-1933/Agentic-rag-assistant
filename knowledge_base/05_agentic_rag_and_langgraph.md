# Agentic RAG and LangGraph

## What is agentic RAG?
Agentic RAG treats retrieval as a loop of reasoning and action. Instead of one retrieval pass, the system plans, retrieves, grades, rewrites, answers, and verifies.

## LangGraph
LangGraph models agents as a graph of nodes and edges with shared state. Nodes are functions. Edges define control flow. Conditional edges allow loops and branching.

## Core nodes
- Planner: decomposes the question into sub-queries
- Retriever: runs hybrid retrieval per sub-query
- Grader: scores relevance of retrieved chunks
- Query Rewriter: rewrites the query when grading fails
- Answerer: generates a grounded answer with citations
- Verifier: checks each claim against cited chunks

## Control flow
The grader decides pass or retry. The rewriter retries up to two times. The verifier checks claims against sources before returning the final answer.
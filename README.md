<div align="center">

# 🧠 Agentic RAG Assistant

### Hybrid Retrieval + LangGraph Reasoning + Full Trace Observability

**BM25 → Chroma Dense → RRF Fusion → Cross-Encoder Reranking → Multi-Agent Reasoning → Citation Grounding → MongoDB Traces**

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Vercel-black?style=for-the-badge&logo=vercel)](https://agentic-rag-assistant-eta.vercel.app)
[![Backend API](https://img.shields.io/badge/⚡_API-Render-46E3B7?style=for-the-badge&logo=render)](https://agentic-rag-api-871m.onrender.com/health)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![React](https://img.shields.io/badge/React_+_Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![MongoDB](https://img.shields.io/badge/MongoDB_Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://mongodb.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6B6B?style=for-the-badge)](https://www.trychroma.com)

</div>

---

## 📖 Overview

**Agentic RAG Assistant** is a production-style Retrieval-Augmented Generation system that answers questions over a private knowledge base using a **hybrid retrieval + multi-agent reasoning loop**.

Instead of a single vector search and one LLM call, it runs a **LangGraph self-correcting graph**:

1. 🧭 **Planner** — decomposes question into sub-queries
2. 🔎 **Hybrid Retriever** — BM25 lexical + dense vector search
3. ⚖️ **RRF Fusion** — merges ranked lists
4. 🎯 **Cross-Encoder Reranker** — re-scores top candidates
5. ⚖️ **Grader** — scores relevance; triggers retry if low
6. ✍️ **Query Rewriter** — reformulates query on failure (max 2 retries)
7. 💡 **Answerer** — generates grounded answer with inline `[chunk_id]` citations
8. ✅ **Verifier** — checks every claim against cited chunks
9. 📊 **LLMOps Logger** — saves full trace to MongoDB `rag_traces`

---

## 🧭 Architecture Flow

```mermaid
flowchart TD
    A[User Question] --> B[Planner Agent]
    B --> C[Hybrid Retriever]
    C --> D[BM25 Search]
    C --> E[Chroma Dense Search]
    D --> F[RRF Fusion]
    E --> F
    F --> G[Cross-Encoder Reranker]
    G --> H[Grader Agent]
    H -->|Relevant| I[Answerer Agent]
    H -->|Not Relevant| J[Query Rewriter]
    J --> C
    I --> K[Verifier Agent]
    K -->|Supported| L[Final Answer + Citations]
    K -->|Unsupported| M[Regenerate / Flag]
    L --> N[(MongoDB rag_traces)]
    M --> N

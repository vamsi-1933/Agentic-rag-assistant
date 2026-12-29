# RAG Fundamentals

## What is Retrieval-Augmented Generation?
Retrieval-Augmented Generation (RAG) combines a retrieval system with a generative LLM. Instead of relying only on model memory, RAG fetches relevant passages from an external corpus and injects them into the prompt.

## Why RAG matters
- Reduces hallucinations by grounding answers in sources
- Allows private or up-to-date knowledge without retraining
- Enables citations for every claim

## Core stages
1. Ingestion: documents are loaded and chunked
2. Indexing: chunks are embedded or indexed lexically
3. Retrieval: the query fetches top-K candidate chunks
4. Generation: the LLM answers using retrieved context

## Failure modes
- Retrieval miss: relevant chunk not in top-K
- Context dilution: too many irrelevant chunks
- Unsupported claims: model answers beyond the context
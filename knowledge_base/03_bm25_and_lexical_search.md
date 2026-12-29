# BM25 and Lexical Search

## What is BM25?
BM25 is a ranking function based on term frequency and inverse document frequency. It scores documents by how well they match query terms.

## Why BM25 still matters
- Extremely fast and cheap
- Strong on exact keywords, identifiers, and rare terms
- Transparent and explainable

## Limitations
- Fails on semantic paraphrases
- Sensitive to tokenization

## Hybrid use
BM25 is often combined with dense retrieval using Reciprocal Rank Fusion to cover both exact and semantic matching.
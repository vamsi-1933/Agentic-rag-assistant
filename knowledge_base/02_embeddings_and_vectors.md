# Embeddings and Vector Search

## What is an embedding?
An embedding maps text into a dense vector in a high-dimensional space. Semantically similar texts have vectors close together.

## Cosine similarity
Similarity is usually measured with cosine similarity between normalized vectors. Higher score means more similar.

## Vector databases
Vector databases store embeddings and support approximate nearest neighbor search. Examples include Chroma, Qdrant, and FAISS.

## Strengths
- Handles paraphrases and semantic similarity
- Works on unstructured text

## Weaknesses
- Similarity is not relevance
- Requires embedding model and index storage
- Can miss exact identifiers such as order IDs
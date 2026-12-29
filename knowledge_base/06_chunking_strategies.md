# Chunking Strategies

## Why chunk documents?
Large language models have limited context windows, and retrieval works best on focused passages. Chunking splits long documents into smaller, retrievable units.

## Common strategies
- Fixed token size with overlap
- Heading-based splitting
- Sentence-aware splitting
- Semantic chunking using embeddings

## Recommended defaults
Use heading-aware splitting first, then chunk by token budget. A maximum of 350 tokens per chunk with 50 tokens of overlap works well for most technical documents.

## Metadata
Every chunk should store chunk_id, doc_id, title, section, token_count, and text. Metadata is essential for citations and trace logs.

## Overlap
Overlap prevents important sentences from being cut across chunk boundaries. Too much overlap wastes storage; 10-15% of chunk size is a good default.
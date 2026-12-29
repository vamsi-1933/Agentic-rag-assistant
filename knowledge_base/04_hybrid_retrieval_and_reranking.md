# Hybrid Retrieval and Reranking

## Hybrid retrieval
Hybrid retrieval combines lexical search and dense vector search. Lexical search catches exact terms and identifiers. Dense search catches paraphrases and semantic meaning.

## Reciprocal Rank Fusion
Reciprocal Rank Fusion (RRF) merges multiple ranked lists. Each chunk receives a score equal to the sum of 1 divided by k plus its rank in each list. A common value for k is sixty.

## Cross-encoder reranking
A cross-encoder takes a query and a chunk together and outputs a relevance score. It is slower than bi-encoder similarity but much more accurate. Reranking the top twenty fused candidates and keeping the top five improves precision.

## Recommended pipeline
1. BM25 top ten
2. Dense top ten
3. RRF fusion
4. Cross-encoder rerank top twenty
5. Keep top five for generation
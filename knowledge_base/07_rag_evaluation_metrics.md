# RAG Evaluation Metrics

## Retrieval metrics
- Recall@K: fraction of questions where a gold chunk appears in the top K retrieved chunks
- Mean Reciprocal Rank: average of reciprocal ranks of the first relevant chunk
- Context precision: proportion of retrieved chunks that are relevant

## Generation metrics
- Faithfulness: every claim in the answer is supported by the retrieved context
- Answer relevancy: the answer directly addresses the question
- Citation accuracy: cited chunks actually contain the claims they support

## Operational metrics
- Average latency per question in milliseconds
- Average cost per question in dollars
- Trace completeness: every pipeline step recorded

## Tools
RAGAS, TruLens, DeepEval, or custom LLM-as-judge prompts. For small projects, custom prompts with Gemini are sufficient.
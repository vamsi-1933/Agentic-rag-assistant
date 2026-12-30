import chromadb
from chromadb.config import Settings as ChromaSettings
from fastembed import TextEmbedding
from app.config import settings
from app.retrieval.chunk_store import load_chunks

_client = None
_collection = None
_embedder = None
_COLLECTION_NAME = "kb_chunks"


def _init():
    global _client, _collection, _embedder
    if _collection is not None:
        return

    _client = chromadb.PersistentClient(
        path=settings.CHROMA_DIR,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    _collection = _client.get_or_create_collection(name=_COLLECTION_NAME)
    _embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

    if _collection.count() == 0:
        chunks = load_chunks()
        texts = [c["text"] for c in chunks]
        ids = [c["chunk_id"] for c in chunks]
        metadatas = [
            {"doc_id": c["doc_id"], "title": c["title"]}
            for c in chunks
        ]
        embeddings = [e.tolist() for e in _embedder.embed(texts)]
        _collection.add(
            documents=texts,
            ids=ids,
            metadatas=metadatas,
            embeddings=embeddings,
        )


def chroma_search(query: str, k: int = 10):
    _init()
    q_emb = [next(_embedder.embed([query])).tolist()]
    res = _collection.query(
        query_embeddings=q_emb,
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    out = []
    for i in range(len(res["ids"][0])):
        cid = res["ids"][0][i]
        doc = res["documents"][0][i]
        meta = res["metadatas"][0][i]
        dist = res["distances"][0][i]
        score = 1.0 / (1.0 + dist)
        out.append({
            "chunk_id": cid,
            "doc_id": meta.get("doc_id"),
            "title": meta.get("title"),
            "text": doc,
            "score": float(score),
        })
    return out
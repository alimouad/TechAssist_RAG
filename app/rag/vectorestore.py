"""Step 5: Store and load chunks in a persistent ChromaDB collection."""

from pathlib import Path

import chromadb

from app.rag.embedding import DEFAULT_EMBEDDING_MODEL, get_chroma_embedding_function

DEFAULT_DB_PATH = "chroma_db"
DEFAULT_COLLECTION_NAME = "it_support_handbook"


def get_collection(
    db_path: str | Path = DEFAULT_DB_PATH,
    collection_name: str = DEFAULT_COLLECTION_NAME,
    embedding_model: str = DEFAULT_EMBEDDING_MODEL,
):
    """Open (or create) a persistent ChromaDB collection using cosine similarity."""
    embedding_fn = get_chroma_embedding_function(embedding_model)
    client = chromadb.PersistentClient(path=str(db_path))
    return client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )


def store_chunks(chunks: list[dict], collection) -> int:
    """Upsert chunks into ChromaDB (safe to re-run without duplicates)."""
    if not chunks:
        raise ValueError("No chunks to store.")

    collection.upsert(
        ids=[c["chunk_id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
    )
    return collection.count()

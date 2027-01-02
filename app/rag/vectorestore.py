"""Step 5: Store and load chunks in ChromaDB (local folder or Docker server)."""

from pathlib import Path

import chromadb

from app.rag.embedding import DEFAULT_EMBEDDING_MODEL, get_chroma_embedding_function

DEFAULT_DB_PATH = "chroma_db"
DEFAULT_COLLECTION_NAME = "it_support_handbook"


def get_chroma_client(host: str = "local", port: int = 8000, db_path: str | Path = DEFAULT_DB_PATH):
    """Return a ChromaDB client (local PersistentClient or remote HttpClient for Docker)."""
    if host == "local":
        return chromadb.PersistentClient(path=str(db_path))
    return chromadb.HttpClient(host=host, port=port)


def get_collection(
    db_path: str | Path = DEFAULT_DB_PATH,
    collection_name: str = DEFAULT_COLLECTION_NAME,
    embedding_model: str = DEFAULT_EMBEDDING_MODEL,
    host: str = "local",
    port: int = 8000,
):
    """Open (or create) a ChromaDB collection using cosine similarity."""
    embedding_fn = get_chroma_embedding_function(embedding_model)
    client = get_chroma_client(host=host, port=port, db_path=db_path)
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

"""Step 6: Search ChromaDB for the most relevant chunks."""


def retrieve(question: str, collection, top_k: int = 3) -> list[dict]:
    """Return the top_k closest chunks for a user question."""
    if not question or not question.strip():
        raise ValueError("Question must not be empty.")

    total = collection.count()
    if total == 0:
        return []

    raw = collection.query(
        query_texts=[question.strip()],
        n_results=min(top_k, total),
        include=["documents", "metadatas", "distances"],
    )

    documents = raw["documents"][0]
    metadatas = raw["metadatas"][0]
    distances = raw["distances"][0]

    return [
        {
            "text": doc,
            "metadata": meta or {},
            "distance": dist,
        }
        for doc, meta, dist in zip(documents, metadatas, distances)
    ]

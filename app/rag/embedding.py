"""Step 4: Turn text into vector embeddings."""

from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from sentence_transformers import SentenceTransformer

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def get_embedding_model(model_name: str = DEFAULT_EMBEDDING_MODEL) -> SentenceTransformer:
    """Load the SentenceTransformer model."""
    return SentenceTransformer(model_name)


def embed_texts(
    texts: list[str],
    model: SentenceTransformer,
    batch_size: int = 32,
):
    """Encode a list of texts into normalized embedding vectors."""
    return model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=False,
    )


def get_chroma_embedding_function(
    model_name: str = DEFAULT_EMBEDDING_MODEL,
) -> SentenceTransformerEmbeddingFunction:
    """Return an embedding function that ChromaDB can use directly."""
    return SentenceTransformerEmbeddingFunction(model_name=model_name)

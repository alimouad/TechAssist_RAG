"""Run the full PDF indexing pipeline: ingestion -> cleaning -> chunking -> ChromaDB."""

from pathlib import Path

from app.core.config import settings
from app.rag.chunking import chunk_pages
from app.rag.cleaning import clean_pages
from app.rag.ingestion import extract_pages, load_jsonl
from app.rag.vectorestore import DEFAULT_COLLECTION_NAME, get_collection, store_chunks

PDF_PATH = "data/The_IT_Support_Handbook.pdf"
CHUNKS_FALLBACK_PATH = Path("data/chunks.jsonl")


def index_handbook(pdf_path: str = PDF_PATH) -> int:
    """Extract, clean, chunk, and store the handbook PDF into ChromaDB."""
    print(f"1. Extracting pages from {pdf_path}...")
    pages = extract_pages(pdf_path)
    print(f"   -> {len(pages)} pages extracted")

    print("2. Cleaning text...")
    cleaned = clean_pages(pages)
    print(f"   -> {len(cleaned)} non-empty pages")

    print("3. Splitting into chunks...")
    chunks = chunk_pages(
        cleaned,
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
    )
    print(f"   -> {len(chunks)} chunks created")

    # Fallback to pre-generated chunks.jsonl if PDF extraction produced 0 chunks
    if not chunks and CHUNKS_FALLBACK_PATH.exists():
        print(f"   -> Loading chunks from {CHUNKS_FALLBACK_PATH}...")
        chunks = load_jsonl(CHUNKS_FALLBACK_PATH)

    print(f"4. Storing {len(chunks)} chunks in ChromaDB ({settings.CHROMA_HOST}:{settings.CHROMA_PORT})...")
    collection = get_collection(
        collection_name=DEFAULT_COLLECTION_NAME,
        embedding_model=settings.EMBEDDING_MODEL,
        host=settings.CHROMA_HOST,
        port=settings.CHROMA_PORT,
    )
    total = store_chunks(chunks, collection)
    print(f"Done! Total chunks in ChromaDB: {total}")
    return total


if __name__ == "__main__":
    index_handbook()

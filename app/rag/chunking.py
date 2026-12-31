"""Step 3: Split cleaned pages into overlapping chunks with metadata."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 150


def chunk_pages(
    pages: list[dict],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:
    """Split each page into chunks while keeping source, page, and section metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = []
    for page_item in pages:
        parts = splitter.split_text(page_item["text"])
        for part_index, part in enumerate(parts, start=1):
            # Simple heading guess: use the first line if it is short
            first_line = part.splitlines()[0].strip() if part.splitlines() else ""
            section = first_line if len(first_line) <= 100 else "unknown"

            chunks.append({
                "chunk_id": f"p{page_item['page']}_c{part_index}",
                "text": part,
                "metadata": {
                    "source": page_item["source"],
                    "page": int(page_item["page"]),
                    "section": section,
                },
            })
    return chunks

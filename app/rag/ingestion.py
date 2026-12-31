"""Step 1: Extract text page by page from a PDF file."""

import json
from pathlib import Path

import pymupdf


def extract_pages(pdf_path: str | Path) -> list[dict]:
    """Read a PDF and return one dict per page: page number, source name, and text."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path.resolve()}")

    pages = []
    with pymupdf.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            pages.append({
                "page": page_number,
                "source": path.name,
                "text": page.get_text("text"),
            })
    return pages


def save_jsonl(records: list[dict], output_path: str | Path) -> None:
    """Save a list of dicts to a JSONL file (one JSON object per line)."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_jsonl(input_path: str | Path) -> list[dict]:
    """Load a list of dicts from a JSONL file."""
    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path.resolve()}")

    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

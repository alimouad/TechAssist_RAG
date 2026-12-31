"""Step 2: Clean raw extracted PDF text."""

import re
import unicodedata


def clean_text(text: str) -> str:
    """Normalize characters and whitespace without removing technical details."""
    # Fix weird Unicode variants (e.g. ligatures, non-breaking spaces)
    text = unicodedata.normalize("NFKC", text)

    # Use "\n" for all line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove invisible control characters, but keep newlines and tabs
    text = "".join(
        ch for ch in text
        if ch in "\n\t" or unicodedata.category(ch)[0] != "C"
    )

    # Collapse repeated spaces/tabs and excessive blank lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_pages(pages: list[dict]) -> list[dict]:
    """Clean every page dict and drop pages that become empty."""
    cleaned_pages = []
    for item in pages:
        cleaned = clean_text(item["text"])
        if cleaned:
            cleaned_pages.append({
                "page": int(item["page"]),
                "source": item["source"],
                "text": cleaned,
            })
    return cleaned_pages

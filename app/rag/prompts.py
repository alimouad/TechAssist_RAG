"""Step 7: Build the prompt and format retrieved sources for the LLM."""

SYSTEM_PROMPT = """You are an IT Support Assistant helping IT technicians.
Answer using ONLY the provided context.

Rules:
- Do not use outside knowledge.
- Do not invent commands, causes, or procedures.
- If the context is insufficient, say that the handbook does not contain enough information.
- Give concise troubleshooting steps when supported by the context.
- Mention source pages when relevant.

Context:
{context}
"""


def format_context(results: list[dict]) -> str:
    """Turn retrieved chunks into a readable context block with source labels."""
    blocks = []
    for i, item in enumerate(results, start=1):
        meta = item.get("metadata", {})
        source = meta.get("source", "Unknown")
        page = meta.get("page", "Unknown")
        blocks.append(f"[Source {i}: {source}, page {page}]\n{item['text']}")
    return "\n\n".join(blocks)


def collect_sources(results: list[dict]) -> list[dict]:
    """Return a deduplicated list of {document, page} sources."""
    sources = []
    seen = set()
    for item in results:
        meta = item.get("metadata", {})
        doc = meta.get("source", "Unknown")
        page = meta.get("page", "Unknown")
        key = (doc, page)
        if key not in seen:
            seen.add(key)
            sources.append({"document": doc, "page": page})
    return sources


def build_messages(question: str, results: list[dict]) -> list[dict]:
    """Build chat messages (system + user) ready to send to an LLM."""
    context = format_context(results)
    return [
        {"role": "system", "content": SYSTEM_PROMPT.format(context=context)},
        {"role": "user", "content": f"Question: {question.strip()}"},
    ]

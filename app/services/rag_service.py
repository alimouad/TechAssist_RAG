"""RAG service using LangChain, ChromaDB, and Groq."""

from functools import lru_cache
from typing import Any

import chromadb
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings
from app.core.exceptions import BadRequestException
from app.rag.prompts import SYSTEM_PROMPT
from app.rag.vectorestore import DEFAULT_COLLECTION_NAME


class RAGService:
    """Retrieves relevant handbook chunks from ChromaDB and generates an answer with Groq."""

    def __init__(
        self,
        collection_name: str = DEFAULT_COLLECTION_NAME,
        top_k: int | None = None,
    ):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing in .env")

        self.top_k = top_k or settings.TOP_K

        # Same embedding model used during PDF indexing
        embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            encode_kwargs={"normalize_embeddings": True},
        )

        # Connect to the ChromaDB Docker service (or local folder if CHROMA_HOST="local")
        if settings.CHROMA_HOST == "local":
            self.vectorstore = Chroma(
                collection_name=collection_name,
                persist_directory="chroma_db",
                embedding_function=embeddings,
            )
        else:
            chroma_client = chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT,
            )
            self.vectorstore = Chroma(
                client=chroma_client,
                collection_name=collection_name,
                embedding_function=embeddings,
            )

        # Groq LLM (temperature=0 keeps answers factual and consistent)
        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0,
        )

        # Reuse the centralized prompt from app/rag/prompts.py
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", "Question: {question}"),
        ])

    @staticmethod
    def _format_context(docs: list[Any]) -> str:
        """Format LangChain Document objects with their PDF source and page number."""
        blocks = []
        for i, doc in enumerate(docs, start=1):
            meta = doc.metadata or {}
            source = meta.get("source", "Unknown")
            page = meta.get("page", "Unknown")
            blocks.append(f"[Source {i}: {source}, page {page}]\n{doc.page_content}")
        return "\n\n".join(blocks)

    @staticmethod
    def _collect_sources(docs: list[Any]) -> list[dict]:
        """Return unique {document, page} citations in order."""
        sources = []
        seen = set()
        for doc in docs:
            meta = doc.metadata or {}
            item = {
                "document": meta.get("source", "Unknown"),
                "page": meta.get("page", "Unknown"),
            }
            key = (item["document"], item["page"])
            if key not in seen:
                seen.add(key)
                sources.append(item)
        return sources

    def ask(self, question: str) -> dict:
        """Run retrieval + generation for a user question."""
        clean_question = question.strip()
        if not clean_question:
            raise BadRequestException("Question must not be empty")

        docs = self.vectorstore.similarity_search(clean_question, k=self.top_k)
        if not docs:
            return {
                "question": clean_question,
                "answer": "The handbook does not contain enough information to answer this question.",
                "sources": [],
            }

        messages = self.prompt.invoke({
            "context": self._format_context(docs),
            "question": clean_question,
        })
        response = self.llm.invoke(messages)

        return {
            "question": clean_question,
            "answer": response.content,
            "sources": self._collect_sources(docs),
        }


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    """Create and cache a single RAGService instance for FastAPI endpoints."""
    return RAGService()

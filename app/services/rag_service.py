"""RAG service using LangChain, ChromaDB, Groq/Agnes AI, and helpers in app/rag/."""

from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.core.exceptions import BadRequestException
from app.rag.prompts import SYSTEM_PROMPT, collect_sources, format_context
from app.rag.vectorestore import DEFAULT_COLLECTION_NAME, get_chroma_client


def _build_llm():
    """Create the LangChain LLM client based on LLM_PROVIDER in .env ('groq' or 'agnes')."""
    provider = settings.LLM_PROVIDER.lower().strip()

    if provider == "agnes":
        if not settings.AGNES_API_KEY:
            raise ValueError("AGNES_API_KEY is missing in .env")
        return ChatOpenAI(
            model=settings.AGNES_MODEL,
            api_key=settings.AGNES_API_KEY,
            base_url=settings.AGNES_BASE_URL,
            temperature=0,
        )

    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing in .env")
    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=0,
    )


class RAGService:
    """Retrieves relevant handbook chunks from ChromaDB and generates an answer with an LLM."""

    def __init__(
        self,
        collection_name: str = DEFAULT_COLLECTION_NAME,
        top_k: int | None = None,
    ):
        self.top_k = top_k or settings.TOP_K

        # Same embedding model used during PDF indexing
        embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            encode_kwargs={"normalize_embeddings": True},
        )

        # Connect to ChromaDB using the shared helper in app/rag/vectorestore.py
        chroma_client = get_chroma_client(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        self.vectorstore = Chroma(
            client=chroma_client,
            collection_name=collection_name,
            embedding_function=embeddings,
        )

        # LLM (Groq or Agnes AI)
        self.llm = _build_llm()

        # Centralized prompt from app/rag/prompts.py
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", "Question: {question}"),
        ])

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

        # Convert LangChain Documents to simple dicts for app/rag/prompts.py helpers
        results = [
            {"text": doc.page_content, "metadata": doc.metadata or {}}
            for doc in docs
        ]

        messages = self.prompt.invoke({
            "context": format_context(results),
            "question": clean_question,
        })
        response = self.llm.invoke(messages)

        return {
            "question": clean_question,
            "answer": response.content,
            "sources": collect_sources(results),
        }


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    """Create and cache a single RAGService instance for FastAPI endpoints."""
    return RAGService()

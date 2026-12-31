"""RAG service reusable by the FastAPI backend."""
import os
from typing import Any

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

SYSTEM_PROMPT = """You are an IT Support Assistant.
Answer using ONLY the provided context.
Do not invent commands, causes, or procedures.
If the context is insufficient, say that the handbook does not contain enough information.
Give concise troubleshooting steps when supported by the context.
Context:
{context}
"""

class RAGService:
    def __init__(
        self,
        persist_directory: str = "chroma_db",
        collection_name: str = "it_support_handbook",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        top_k: int = 3,
    ):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is missing.")

        embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            encode_kwargs={"normalize_embeddings": True},
        )
        self.vectorstore = Chroma(
            collection_name=collection_name,
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        self.top_k = top_k
        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            api_key=api_key,
            temperature=0,
        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", "Question: {question}"),
        ])

    @staticmethod
    def _context(docs: list[Any]) -> str:
        parts = []
        for i, doc in enumerate(docs, 1):
            meta = doc.metadata or {}
            parts.append(
                f"[Source {i}: {meta.get('source', 'Unknown')}, "
                f"page {meta.get('page', 'Unknown')}]\\n{doc.page_content}"
            )
        return "\\n\\n".join(parts)

    @staticmethod
    def _sources(docs: list[Any]) -> list[dict]:
        output, seen = [], set()
        for doc in docs:
            meta = doc.metadata or {}
            item = {
                "document": meta.get("source", "Unknown"),
                "page": meta.get("page", "Unknown"),
            }
            key = (item["document"], item["page"])
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    def ask(self, question: str) -> dict:
        if not question or not question.strip():
            raise ValueError("Question must not be empty.")

        docs = self.vectorstore.similarity_search(question.strip(), k=self.top_k)
        if not docs:
            answer = "The handbook does not contain enough information to answer this question."
            return {"question": question, "answer": answer, "sources": []}

        messages = self.prompt.invoke({
            "context": self._context(docs),
            "question": question.strip(),
        })
        response = self.llm.invoke(messages)
        return {
            "question": question,
            "answer": response.content,
            "sources": self._sources(docs),
        }

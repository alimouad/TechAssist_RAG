"""RAG query endpoint: ask an IT support question and save the result."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.schemas.query import QueryRequest, QueryResponse
from app.services.auth_service import get_current_user
from app.services.history_service import save_query
from app.services.rag_service import RAGService, get_rag_service

router = APIRouter(tags=["RAG Query"])


@router.post("/query", response_model=QueryResponse)
def ask_question(
    body: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    rag: RAGService = Depends(get_rag_service),
):
    """Run the RAG pipeline for the user's question and save it to history."""
    result = rag.ask(body.question)

    saved = save_query(
        db=db,
        user_id=current_user.id,
        question=result["question"],
        answer=result["answer"],
    )

    return QueryResponse(
        id=saved.id,
        question=saved.question,
        answer=saved.answer,
        sources=result["sources"],
        created_at=saved.created_at,
    )

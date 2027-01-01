"""Business logic for saving and reading user query history."""

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.query import Query


def save_query(db: Session, user_id: int, question: str, answer: str) -> Query:
    """Save a question and its RAG answer to PostgreSQL."""
    record = Query(
        user_id=user_id,
        question=question,
        answer=answer,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_user_history(
    db: Session,
    user_id: int,
    page: int = 1,
    limit: int = 10,
) -> dict:
    """Return paginated query history belonging only to the given user."""
    base_query = db.query(Query).filter(Query.user_id == user_id)
    total = base_query.count()

    offset = (page - 1) * limit
    items = (
        base_query.order_by(Query.created_at.desc(), Query.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
    }


def get_query_by_id(db: Session, query_id: int, user_id: int) -> Query:
    """Return one query by ID, ensuring it belongs to the requesting user."""
    record = db.query(Query).filter(Query.id == query_id).first()
    if not record:
        raise NotFoundException("Query not found")

    # Prevent a user from reading another user's query history
    if record.user_id != user_id:
        raise ForbiddenException("You do not have access to this query")

    return record

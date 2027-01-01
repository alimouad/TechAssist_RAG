"""History endpoints: list past queries and view one query in detail."""

from fastapi import APIRouter, Depends, Query as QueryParam
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.schemas.query import HistoryItem, PaginatedHistoryResponse
from app.services.auth_service import get_current_user
from app.services.history_service import get_query_by_id, get_user_history

router = APIRouter(prefix="/history", tags=["History"])


@router.get("", response_model=PaginatedHistoryResponse)
def list_history(
    page: int = QueryParam(1, ge=1),
    limit: int = QueryParam(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return paginated query history for the logged-in user."""
    return get_user_history(db, user_id=current_user.id, page=page, limit=limit)


@router.get("/{query_id}", response_model=HistoryItem)
def get_history_detail(
    query_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return one query by ID (only if it belongs to the logged-in user)."""
    return get_query_by_id(db, query_id=query_id, user_id=current_user.id)

"""Pydantic schemas for RAG queries and user query history."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class QueryRequest(BaseModel):
    """Input sent to POST /query."""

    question: str = Field(min_length=1)


class SourceItem(BaseModel):
    """One handbook source (PDF name + page number) used to answer."""

    document: str
    page: int | str


class QueryResponse(BaseModel):
    """Output returned by POST /query."""

    id: int
    question: str
    answer: str
    sources: list[SourceItem]
    created_at: datetime


class HistoryItem(BaseModel):
    """One saved question/answer record from the database."""

    id: int
    question: str
    answer: str
    created_at: datetime

    # Allow Pydantic to read fields directly from an SQLAlchemy Query model
    model_config = ConfigDict(from_attributes=True)


class PaginatedHistoryResponse(BaseModel):
    """Paginated list of history items returned by GET /history."""

    items: list[HistoryItem]
    total: int
    page: int
    limit: int

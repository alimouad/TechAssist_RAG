"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import auth, health, history, query
from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.models import query as query_model  # noqa: F401
from app.models import user as user_model  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create PostgreSQL tables on startup if they do not exist yet."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="IT Support AI Assistant powered by RAG, LangChain, ChromaDB, and Groq.",
    lifespan=lifespan,
)

# Register centralized error handlers (400, 401, 403, 404, 500)
register_exception_handlers(app)

# Register API routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(query.router)
app.include_router(history.router)


@app.get("/")
def root():
    """Simple root endpoint."""
    return {"message": f"Welcome to {settings.APP_NAME}"}

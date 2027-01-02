"""Application configuration loaded from the .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central settings class. Pydantic reads values automatically from .env."""

    # App
    APP_NAME: str = "IT Support AI Assistant"
    DEBUG: bool = True

    # PostgreSQL Database
    DATABASE_URL: str = "postgresql+psycopg://postgres:change_me@db:5432/it_support_db"

    # JWT Authentication
    SECRET_KEY: str = "change_me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # LLM Provider ("groq" or "agnes")
    LLM_PROVIDER: str = "groq"

    # Groq LLM
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Agnes AI LLM (OpenAI-compatible)
    AGNES_API_KEY: str = ""
    AGNES_BASE_URL: str = "https://apihub.agnes-ai.com/v1"
    AGNES_MODEL: str = "agnes-3.0-flash"

    # ChromaDB
    CHROMA_HOST: str = "chroma"
    CHROMA_PORT: int = 8000

    # RAG Parameters
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 150
    TOP_K: int = 3

    # Tell Pydantic to load variables from ".env" and ignore extra keys
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Single shared settings instance imported across the project
settings = Settings()

# TechAssist RAG — IT Support AI Assistant

An AI-powered IT Support assistant built with **Retrieval-Augmented Generation (RAG)** over *The IT Support Handbook*. It helps IT technicians diagnose and resolve technical incidents with accurate, source-cited answers.

---

## Tech Stack

- **API Framework:** FastAPI + Uvicorn
- **RAG & Orchestration:** LangChain (`langchain-chroma`, `langchain-huggingface`, `langchain-groq`, `langchain-openai`)
- **Vector Database:** ChromaDB
- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim, cosine similarity)
- **LLM Providers:** Groq (`llama-3.3-70b-versatile`) or Agnes AI (`agnes-3.0-flash`)
- **Relational Database:** PostgreSQL + SQLAlchemy
- **Authentication:** JWT (`python-jose`) + bcrypt password hashing (`passlib`)
- **Configuration:** `pydantic-settings` + `.env`
- **Containerization:** Docker & Docker Compose

---

## Project Structure

```text
TechAssist_RAG/
├── app/
│   ├── api/            # FastAPI routes (auth, query, history, health)
│   ├── core/           # Config (.env), DB session, JWT/bcrypt security, exception handlers
│   ├── models/         # SQLAlchemy models (users, queries)
│   ├── schemas/        # Pydantic request/response schemas
│   ├── rag/            # Modular RAG steps (ingestion, cleaning, chunking, embedding, vectorestore, retriever, prompts, index_pdf)
│   ├── services/       # Business logic (auth_service, history_service, rag_service)
│   └── main.py         # FastAPI entry point & lifespan table creation
├── data/               # Source PDF (The_IT_Support_Handbook.pdf) and intermediate JSONL files
├── notebooks/          # Step-by-step exploration notebooks (01 to 05)
├── tests/              # Unit and integration tests
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## Setup & Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update `.env` with your database credentials, JWT secret, and LLM API key:
   - **Using Groq:**
     ```env
     LLM_PROVIDER=groq
     GROQ_API_KEY=your_real_groq_api_key
     GROQ_MODEL=llama-3.3-70b-versatile
     ```
   - **Using Agnes AI:**
     ```env
     LLM_PROVIDER=agnes
     AGNES_API_KEY=your_real_agnes_api_key
     AGNES_BASE_URL=https://apihub.agnes-ai.com/v1
     AGNES_MODEL=agnes-3.0-flash
     ```

---

## Running with Docker Compose (Recommended)

1. Build and start all services (`api`, `db`, `chroma`, `pgadmin`):
   ```bash
   docker compose up --build
   ```

2. Index *The IT Support Handbook* into ChromaDB (**run once**; data persists in the `chroma_data` Docker volume):
   ```bash
   docker compose exec api python -m app.rag.index_pdf
   ```

3. Open Swagger UI in your browser:
   - API Docs: `http://localhost:8000/docs`
   - pgAdmin: `http://localhost:5050`

---

## Running Locally (Development)

Requires Python 3.12 (recommended via `uv`) and running PostgreSQL + ChromaDB instances:

```bash
uv venv .venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt

# Start DB and ChromaDB via Docker
docker compose up -d db chroma

# Start FastAPI
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | No | Check API and PostgreSQL connectivity |
| `POST` | `/auth/register` | No | Register a new user account |
| `POST` | `/auth/login` | No | Authenticate and receive a JWT access token |
| `GET` | `/auth/me` | JWT | Get the currently authenticated user's profile |
| `POST` | `/query` | JWT | Ask an IT support question, get answer + PDF page sources, and save to history |
| `GET` | `/history` | JWT | List paginated query history for the logged-in user (`?page=1&limit=10`) |
| `GET` | `/history/{id}` | JWT | Get details of a specific query (user-isolated) |

---

## RAG Pipeline Overview

1. **Ingestion (`app/rag/ingestion.py`):** Extracts text page by page from `The_IT_Support_Handbook.pdf` using PyMuPDF while preserving page numbers.
2. **Cleaning (`app/rag/cleaning.py`):** Normalizes Unicode (`NFKC`), line endings, and whitespace without stripping technical commands or paths.
3. **Chunking (`app/rag/chunking.py`):** Splits text using `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) to preserve troubleshooting context and metadata (`source`, `page`, `section`).
4. **Embeddings & Vector Store (`app/rag/embedding.py`, `app/rag/vectorestore.py`):** Encodes chunks with `all-MiniLM-L6-v2` and stores them in ChromaDB using cosine similarity.
5. **Retrieval & Generation (`app/services/rag_service.py`, `app/rag/prompts.py`):** Retrieves Top-K passages and prompts the LLM to answer strictly from the retrieved context and cite document sources and pages.

---

## Tests & Coverage

Run unit and integration tests with coverage on `app/services`:

```bash
pytest --cov=app/services --cov-report=term --cov-report=html
```

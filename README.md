# Question Generation using NLP

A full-stack learning tool that turns study notes and PDFs into grounded subjective questions. The platform lets users upload documents, extracts readable text, builds retrieval context, generates questions with an LLM, validates them against the source material, and stores the resulting question history.

## Features

- User registration, login, JWT authentication, and admin login
- Document upload for notes and PDFs
- Text extraction and document chunking
- RAG-style retrieval with sentence-transformer embeddings
- Subjective question generation using Groq or local Ollama
- Bloom's Taxonomy and question-type controls
- Question validation and answer outline generation
- Question history and admin metrics
- FastAPI backend with Next.js frontend

## Tech Stack

- Frontend: Next.js 14, React 18, TypeScript
- Backend: FastAPI, SQLAlchemy, Pydantic
- Database: PostgreSQL with pgvector
- Cache/queue support: Redis
- AI providers: Groq or Ollama
- Embeddings: sentence-transformers
- Dev tooling: Docker Compose, npm workspaces, pytest

## Repository Structure

```text
apps/
  api/              FastAPI backend
  web/              Next.js frontend
docs/               API and prompt contracts
infra/scripts/      Local setup scripts
docker-compose.yml  Postgres + Redis services
```

## Prerequisites

Install these before running the project:

- Node.js 20+
- npm 10+
- Python 3.11 or 3.12
- Docker Desktop
- A Groq API key, or a local Ollama model

Python 3.13 may work for some routes, but Python 3.11/3.12 is recommended because this project uses ML and embedding dependencies.

## Environment Variables

Create a `.env` file in the repository root.

```env
# Backend
APP_ENV=development
API_HOST=0.0.0.0
API_PORT=8000

DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/adaptive_learning
ALLOW_SQLITE_FALLBACK=false
REDIS_URL=redis://localhost:6379/0

JWT_SECRET=change-this-secret
JWT_EXP_MINUTES=60

ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=admin123

# LLM provider: groq or ollama
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=llama-3.3-70b-versatile

# Ollama fallback/local option
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3

# Embeddings
EMBEDDING_PROVIDER=sentence-transformers
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DIMENSIONS=384
EMBEDDING_DEVICE=cpu
EMBEDDING_BATCH_SIZE=32
REUSE_SIMILARITY_THRESHOLD=0.85

# RAG
RAG_ENABLED=true
RAG_CHUNK_SIZE=1200
RAG_CHUNK_OVERLAP=200
RAG_TOP_K=12
RAG_QUERY_COUNT=6
RAG_MAX_CONTEXT_CHARS=12000
RAG_MIN_SIMILARITY=0.2
RAG_MMR_LAMBDA=0.7

# Frontend
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Do not commit your real `.env` file. It is already ignored by git.

## Setup

From the repository root:

```powershell
cd D:\AdaptiveLearningPlatform
```

Start Postgres and Redis:

```powershell
docker compose up -d postgres redis
```

Install frontend dependencies:

```powershell
npm install
```

Create and install the API environment:

```powershell
py -3.12 -m venv apps/api/.venv
.\apps\api\.venv\Scripts\python.exe -m pip install --upgrade pip
.\apps\api\.venv\Scripts\python.exe -m pip install -e apps/api
```

If `py -3.12` is not available, use your installed Python 3.11/3.12 executable.

## Running Locally

Start the backend in one terminal:

```powershell
.\apps\api\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir apps/api
```

Start the frontend in another terminal:

```powershell
npm run dev:web
```

Open the app:

```text
http://localhost:3000
```

API health check:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "service": "adaptive-learning-api",
  "db_type": "postgresql"
}
```

## Using Ollama Instead of Groq

Install Ollama, then pull a model:

```powershell
ollama pull llama3
```

Update `.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

Make sure Ollama is running before generating questions.

## Main App Flow

1. Register or log in.
2. Upload a notes file or PDF.
3. Generate questions from the uploaded document.
4. Choose question count, difficulty, Bloom's levels, and question types.
5. Review generated questions and answer outlines.
6. View previous generation runs from history.

## API Overview

Key endpoints:

- `GET /health`
- `POST /v1/auth/register`
- `POST /v1/auth/login`
- `POST /v1/auth/admin/login`
- `GET /v1/auth/me`
- `POST /v1/documents/upload`
- `GET /v1/documents`
- `POST /v1/generation/runs`
- `GET /v1/generation/runs/{run_id}`
- `GET /v1/questions/{run_id}`
- `GET /v1/history/runs`
- `GET /v1/admin/metrics`

More details are in `docs/api-contracts.md`.

## Testing

Run backend tests:

```powershell
.\apps\api\.venv\Scripts\python.exe -m pytest apps/api/tests
```

Run frontend lint:

```powershell
npm run lint:web
```

## Troubleshooting

Check Docker services:

```powershell
docker compose ps
```

Postgres is exposed on host port `5433`, not `5432`:

```powershell
Test-NetConnection localhost -Port 5433
```

Redis is exposed on port `6379`:

```powershell
Test-NetConnection localhost -Port 6379
```

If generation fails, check:

- `GROQ_API_KEY` is set when using Groq
- Ollama is running when `LLM_PROVIDER=ollama`
- The uploaded document has readable text
- The backend is running on `http://localhost:8000`
- The frontend has `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`

The first upload or generation may take longer because the embedding model can be downloaded and loaded on first use.

## License

No license has been specified yet.

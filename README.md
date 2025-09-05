# healthcare-rag-chat

Conversational AI application to chat with healthcare documents (PDF, DOCX, TXT).

## Features
- Ingest PDF, DOCX, TXT healthcare documents
- Extract and preprocess text including medical abbreviations handling
- Chunk documents for retrieval
- Create embeddings and store in a local Chroma (filesystem) vector store
- FastAPI backend exposing ingest, search, and chat endpoints
- React frontend with chat UI, document upload, and source citation display
- Dockerized backend & frontend and docker-compose orchestration
- Sample anonymized documents included
- Medical disclaimer and privacy-first default behavior

## Architecture Overview
1. Frontend (React) sends documents or user queries to backend.
2. Backend ingests docs, extracts text, pre-processes, chunks, and stores embeddings in Chroma.
3. Retrieval module finds relevant chunks for a query and composes context.
4. LLM (OpenAI or local Hugging Face) generates answers with citations and a medical disclaimer.

## Requirements
- Docker & docker-compose (preferred)
- Python 3.10+

## Environment variables (.env)
See `.env.example`.

## Quick start (Docker)
```bash
cp .env.example .env
# Fill OPENAI_API_KEY if using OpenAI, otherwise set USE_LOCAL_MODEL=1
docker-compose up --build
# Visit http://localhost:3000
```

## Local development (without Docker)
### Backend
```bash
python -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload --port 8000
```
### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints
- `POST /ingest` — upload a document (multipart/form-data: file) to ingest and index
- `GET /docs` — list indexed documents and metadata
- `POST /query` — body `{ "query": "...", "top_k": 3 }` returns chat response + citations
- `POST /chat` — conversational endpoint with `history` for context maintenance

## Security & Privacy
- No real patient data included. Sample docs are anonymized.
- Files submitted are stored only if `STORE_UPLOADS=true`. Default production suggestion: false.
- Medical disclaimer shown in responses. Not a substitute for professional medical advice.

## Testing
Run pytest in `backend/`:
```bash
pytest backend/app/tests
```

## Limitations & Assumptions
- This demo uses OpenAI or a sentence transformer for embeddings — modify `embeddings.py` to plug other providers.
- Chroma is used locally for vector store. For production, migrate to Pinecone/Weaviate.

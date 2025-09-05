# main.py
"""
FastAPI app. Endpoints:
- POST /ingest  -> upload & index file
- POST /query   -> query
- GET  /docs    -> list documents and meta_store
"""

import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from .ingest import ingest_file
from .schemas import IngestResponse, QueryRequest, QueryResponse
from .retrieval import retrieve_and_answer
from .embeddings import list_documents_visualizable

app = FastAPI(title="Healthcare RAG Chat - Pinecone + Local Llama")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)


@app.post("/ingest", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)):
    filename = Path(UPLOAD_DIR) / file.filename
    content = await file.read()
    with open(filename, "wb") as f:
        f.write(content)

    try:
        res = ingest_file(str(filename))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return IngestResponse(doc_id=res["doc_id"], pages=res["pages"], chunks_indexed=res["chunks_indexed"])


@app.post("/query", response_model=QueryResponse)
async def query_endpoint(q: QueryRequest):
    try:
        resp = retrieve_and_answer(q.query, top_k=q.top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return QueryResponse(answer=resp["answer"], citations=resp["citations"], disclaimer=resp["disclaimer"])


@app.get("/docs")
async def list_docs():
    store = list_documents_visualizable()
    documents = list(store.get("documents", {}).keys())
    # return both simple list and full meta store for UI
    return {"documents": documents, "meta_store": store}

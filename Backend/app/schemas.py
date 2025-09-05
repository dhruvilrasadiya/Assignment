# schemas.py
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class IngestResponse(BaseModel):
    doc_id: str
    pages: int
    chunks_indexed: int

class QueryRequest(BaseModel):
    query: str
    top_k: int = 3
    history: Optional[List[dict]] = None

class QueryResponse(BaseModel):
    answer: str
    citations: List[Dict[str, Any]]
    disclaimer: str

# embeddings.py
"""
Generate embeddings locally with sentence-transformers and store in Pinecone.
Also maintain a small local pinecone_meta.json to help visualize uploaded docs and their chunk excerpts.
"""

import os
import json
from typing import List, Dict, Any, Optional

from sentence_transformers import SentenceTransformer
import numpy as np
import pinecone

# Config via env
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")
PINECONE_INDEX = os.getenv("PINECONE_INDEX", "healthcare-docs")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
META_STORE = os.getenv("PINECONE_META_STORE", "./pinecone_meta.json")

if not PINECONE_API_KEY or not PINECONE_ENV:
    raise EnvironmentError("Please set PINECONE_API_KEY and PINECONE_ENV in environment variables.")

# Initialize sentence-transformers model
model = SentenceTransformer(EMBED_MODEL)

# Initialize Pinecone
pinecone.init(api_key=PINECONE_API_KEY, environment=PINECONE_ENV)

# Create index if missing
if PINECONE_INDEX not in pinecone.list_indexes():
    sample_vec = model.encode(["hello"], show_progress_bar=False)
    dim = int(np.array(sample_vec).shape[-1])
    pinecone.create_index(name=PINECONE_INDEX, dimension=dim, metric="cosine")

index = pinecone.Index(PINECONE_INDEX)


def _load_meta_store() -> Dict[str, Any]:
    if os.path.exists(META_STORE):
        with open(META_STORE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"documents": {}}


def _save_meta_store(data: Dict[str, Any]) -> None:
    with open(META_STORE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def create_embeddings_for_chunks(
    chunks: List[Dict[str, Any]], metadata: Optional[Dict[str, Any]] = None
) -> int:
    """
    chunks: list of { "id": "<uuid>", "text": "..." }
    metadata: optional dict to attach to every chunk (e.g. {"source": filename})
    Stores vectors in pinecone and updates a local meta JSON for visualization.
    """
    texts = [c["text"] for c in chunks]
    ids = [c["id"] for c in chunks]

    # generate embeddings
    embeddings = model.encode(texts, show_progress_bar=False).tolist()

    # build metadata for each vector
    metadatas = []
    for idx, cid in enumerate(ids):
        md = dict(metadata or {})
        md.update({"chunk_id": cid, "text_excerpt": texts[idx][:400]})
        metadatas.append(md)

    # upsert in batches
    batch_size = 64
    for i in range(0, len(ids), batch_size):
        to_upsert = [
            (ids[j], embeddings[j], metadatas[j])
            for j in range(i, min(i + batch_size, len(ids)))
        ]
        index.upsert(vectors=to_upsert)

    # Update local metadata store for easy visualization
    store = _load_meta_store()
    source = metadata.get("source") if metadata else "unknown"
    if source not in store["documents"]:
        store["documents"][source] = []

    for j, cid in enumerate(ids):
        store["documents"][source].append({
            "chunk_id": cid,
            "text_excerpt": texts[j][:400]
        })

    _save_meta_store(store)

    return len(ids)


def query_embeddings(query: str, top_k: int = 3) -> Dict[str, Any]:
    """
    Query pinecone for nearest neighbors to the query string.
    Returns structure:
    {"documents": [[excerpt1, excerpt2,...]], "metadatas": [[md1,md2,...]], "distances": [[score1,score2,...]]}
    """
    q_emb = model.encode([query], show_progress_bar=False).tolist()[0]
    resp = index.query(vector=q_emb, top_k=top_k, include_values=False, include_metadata=True)
    docs = []
    metadatas = []
    dists = []
    for match in resp.get("matches", []):
        met = match.get("metadata", {})
        excerpt = met.get("text_excerpt", "")
        docs.append(excerpt)
        metadatas.append(met)
        dists.append(match.get("score"))
    return {"documents": [docs], "metadatas": [metadatas], "distances": [dists]}


def list_documents_visualizable() -> Dict[str, Any]:
    """Return the local metadata store for UI visualization."""
    return _load_meta_store()

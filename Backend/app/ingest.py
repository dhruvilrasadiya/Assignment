# ingest.py
"""
File ingestion: extract text from PDF/DOCX/TXT, chunk, and call embeddings.create_embeddings_for_chunks.
"""

import os
import uuid
from typing import List
from pathlib import Path

from PyPDF2 import PdfReader
import docx

from .utils import normalize_text
from .embeddings import create_embeddings_for_chunks

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
MAX_CHUNK = int(os.getenv("MAX_CHUNK_SIZE", 1000))
OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))

os.makedirs(UPLOAD_DIR, exist_ok=True)


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    return "\n".join(texts)


def extract_text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def chunk_text(text: str, max_len=MAX_CHUNK, overlap=OVERLAP) -> List[dict]:
    """
    Simple word-based chunking. Returns list of {"id": uuid, "text": chunk}
    """
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + max_len]
        chunk_text = " ".join(chunk_words)
        chunks.append({"id": str(uuid.uuid4()), "text": normalize_text(chunk_text)})
        i += max_len - overlap
    return chunks


def ingest_file(file_path: str) -> dict:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        raw = extract_text_from_pdf(file_path)
    elif ext in (".docx",):
        raw = extract_text_from_docx(file_path)
    elif ext == ".txt":
        raw = extract_text_from_txt(file_path)
    else:
        raise ValueError("Unsupported file type: " + ext)

    chunks = chunk_text(raw)
    num_indexed = create_embeddings_for_chunks(chunks, metadata={"source": Path(file_path).name})
    return {"doc_id": str(uuid.uuid4()), "pages": 1, "chunks_indexed": num_indexed}

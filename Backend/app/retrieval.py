# retrieval.py
"""
Retrieval and LLM logic — local-only Llama via llama_cpp.
No HF API usage anywhere.
"""

import os
from dotenv import load_dotenv

from .embeddings import query_embeddings
from .utils import normalize_text

load_dotenv()

MEDICAL_DISCLAIMER = (
    "I am an AI language model and not a medical professional. This information "
    "is for informational purposes only and not a substitute for professional medical advice."
)

# Local Llama config
LOCAL_MODEL_PATH = os.getenv("LOCAL_MODEL_PATH")
if not LOCAL_MODEL_PATH:
    raise EnvironmentError("Please set LOCAL_MODEL_PATH to the local Llama 3.1-8b model file (ggml/gguf)")

# We'll use llama_cpp via llama-cpp-python
llm = None


def get_llm():
    global llm
    if llm is not None:
        return llm
    try:
        from llama_cpp import Llama
    except Exception as e:
        raise RuntimeError("Failed to import llama_cpp. Ensure llama-cpp-python is installed.") from e

    # initialize local Llama
    llm = Llama(model_path=LOCAL_MODEL_PATH, n_ctx=2048, n_threads=int(os.getenv("LLAMA_THREADS", "8")))
    return llm


def run_llm(prompt: str, max_new_tokens: int = 512) -> str:
    client = get_llm()
    out = client(prompt, max_tokens=max_new_tokens, echo=False)
    if isinstance(out, dict) and "choices" in out:
        return out["choices"][0]["text"].strip()
    # fallback
    return str(out)


def retrieve_and_answer(query: str, top_k: int = 3) -> dict:
    q = normalize_text(query)
    results = query_embeddings(q, top_k=top_k)

    docs = []
    for i, doc in enumerate(results["documents"][0]):
        docs.append({
            "text": doc,
            "source": results["metadatas"][0][i].get("source", "unknown"),
            "distance": results["distances"][0][i]
        })

    context_text = "\n\n".join([f"Source: {d['source']}\n{d['text']}" for d in docs])

    prompt = (
        "You are a concise and helpful healthcare assistant. Use ONLY the provided context to answer the question. "
        "Provide a short answer (1-2 sentences) and include inline source citations in square brackets like [source].\n\n"
        f"CONTEXT:\n{context_text}\n\nQUESTION: {q}\n\nAnswer concisely:"
    )

    answer = run_llm(prompt, max_new_tokens=256)

    return {
        "answer": answer,
        "citations": [{"source": d["source"], "text_excerpt": d["text"][:300]} for d in docs],
        "disclaimer": MEDICAL_DISCLAIMER
    }

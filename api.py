import os
import json
import faiss
import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from groq import Groq

# ---------------- CONFIG ----------------
DATA_DIR = "data"
CHUNKS_FILE = os.path.join(DATA_DIR, "chunks.json")
FAISS_INDEX_FILE = os.path.join(DATA_DIR, "faiss.index")

TOP_K = 5
SIMILARITY_THRESHOLD = 0.35  # PDF relevance cutoff

# ---------------- APP ----------------
app = FastAPI(title="VIT Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- LOAD MODELS ----------------
print("🔹 Loading embedding model...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

print("🔹 Loading chunks...")
with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("🔹 Loading FAISS index...")
index = faiss.read_index(FAISS_INDEX_FILE)

print("✅ Backend ready!")

# ---------------- LLM ----------------
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ---------------- SCHEMA ----------------


class Question(BaseModel):
    question: str

# ---------------- RETRIEVAL ----------------


def retrieve_chunks(question: str):
    query_vec = embedder.encode([question]).astype("float32")
    distances, indices = index.search(query_vec, TOP_K)

    results = []
    for score, idx in zip(distances[0], indices[0]):
        if idx != -1 and score < SIMILARITY_THRESHOLD:
            results.append(chunks[idx])

    return results

# ---------------- ENDPOINT ----------------


@app.post("/ask")
def ask_bot(data: Question):
    question = data.question.strip()
    retrieved_chunks = retrieve_chunks(question)

    # -------- CASE 1: PDFs ARE RELEVANT --------
    if retrieved_chunks:
        context = "\n\n".join(retrieved_chunks)

        prompt = f"""
You are VIT Assistant.
Answer using ONLY the context below.
Be concise and factual.

Context:
{context}

Question:
{question}

Answer:
"""
    # -------- CASE 2: NORMAL LLM ANSWER --------
    else:
        prompt = f"""
You are a helpful AI assistant.
Answer the question clearly and accurately.

Question:
{question}

Answer:
"""

    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=300,
    )

    return {"answer": response.choices[0].message.content.strip()}

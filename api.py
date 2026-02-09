from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
from groq import Groq

# -------------------- CONFIG --------------------

PDF_FOLDER = "data/pdfs"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5

# -------------------- APP --------------------

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- MODELS --------------------

print("🔹 Loading embedding model...")
embed_model = SentenceTransformer(EMBEDDING_MODEL)

groq_client = Groq()

# -------------------- LOAD PDF TEXT --------------------


def load_all_text():
    text = ""
    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            reader = PdfReader(os.path.join(PDF_FOLDER, file))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    return text


def chunk_text(text, size=500):
    return [text[i:i + size] for i in range(0, len(text), size)]


print("🔹 Loading documents...")
raw_text = load_all_text()
chunks = chunk_text(raw_text)

# -------------------- VECTOR STORE --------------------

print("🔹 Building vector index...")
embeddings = embed_model.encode(chunks)
index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(np.array(embeddings))

print("✅ Backend ready!")

# -------------------- API SCHEMA --------------------


class Question(BaseModel):
    question: str

# -------------------- ASK ENDPOINT --------------------


@app.post("/ask")
def ask_bot(data: Question):
    query = data.question.strip()

    if not query:
        return {"answer": "Please ask a valid question."}

    # 1️⃣ Retrieve relevant chunks
    query_embedding = embed_model.encode([query])
    _, indices = index.search(np.array(query_embedding), TOP_K)
    retrieved_chunks = [chunks[i] for i in indices[0]]

    context = "\n".join(retrieved_chunks)

    # 2️⃣ Prompt LLM (grounded, no hallucination)
    prompt = f"""
You are a VIT University assistant.

Answer the question using ONLY the information provided below.
Be clear, concise, and student-friendly.
Do NOT mention sources, page numbers, or section titles.

Context:
{context}

Question:
{query}

Answer:
"""

    # 3️⃣ Call Groq (LLaMA-3)
    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=200
    )

    return {
        "answer": response.choices[0].message.content.strip()
    }

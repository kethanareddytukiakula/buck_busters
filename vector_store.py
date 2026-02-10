import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

CHUNKS_FILE = "data/chunks.json"
FAISS_INDEX_FILE = "data/faiss.index"

print("🔹 Loading chunks...")
with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("🔹 Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("🔹 Creating embeddings...")
embeddings = model.encode(chunks, show_progress_bar=True)
embeddings = np.array(embeddings).astype("float32")

dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(embeddings)

os.makedirs("data", exist_ok=True)
faiss.write_index(index, FAISS_INDEX_FILE)

print("✅ FAISS vector database created successfully")
print(f"📦 Total chunks indexed: {len(chunks)}")
print(f"💾 Saved to: {FAISS_INDEX_FILE}")

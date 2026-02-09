from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from pypdf import PdfReader
import os

PDF_FOLDER = "data/pdfs"


def load_and_chunk():
    full_text = ""
    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            reader = PdfReader(os.path.join(PDF_FOLDER, file))
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"

    chunks = []
    chunk_size = 500
    overlap = 100
    start = 0

    while start < len(full_text):
        end = start + chunk_size
        chunks.append(full_text[start:end])
        start += chunk_size - overlap

    return chunks


def build_index(chunks):
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(chunks)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings))

    return index, model


def ask_question(question, index, model, chunks, k=3):
    question_embedding = model.encode([question])
    distances, indices = index.search(question_embedding, k)

    results = []
    for idx in indices[0]:
        results.append(chunks[idx])

    return results


if __name__ == "__main__":
    chunks = load_and_chunk()
    index, model = build_index(chunks)

    question = "What is the attendance requirement?"
    results = ask_question(question, index, model, chunks)

    print(f"\nQuestion: {question}\n")
    print("Top relevant document chunks:\n")

    for i, res in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(res)
        print()

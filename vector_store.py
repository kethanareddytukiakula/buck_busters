from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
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

    # chunking
    chunks = []
    chunk_size = 500
    overlap = 100
    start = 0

    while start < len(full_text):
        end = start + chunk_size
        chunks.append(full_text[start:end])
        start += chunk_size - overlap

    return chunks


def create_faiss_index(chunks):
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(chunks)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))

    return index, model


if __name__ == "__main__":
    chunks = load_and_chunk()
    index, model = create_faiss_index(chunks)

    print("✅ FAISS vector database created successfully")
    print(f"Total chunks indexed: {len(chunks)}")

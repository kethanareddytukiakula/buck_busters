import os
import re
import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

PDF_FOLDER = "data/pdfs"


# -----------------------------------
# STEP 1: Load text from PDFs
# -----------------------------------
def load_all_text():
    full_text = ""
    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            path = os.path.join(PDF_FOLDER, file)
            reader = PdfReader(path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
    return full_text


# -----------------------------------
# STEP 2: Chunk the text
# -----------------------------------
def chunk_text(text, chunk_size=500, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


# -----------------------------------
# STEP 3: Build FAISS index
# -----------------------------------
def build_index(chunks):
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(chunks)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings))

    return index, model


# -----------------------------------
# STEP 4: Generate concise answer
# -----------------------------------
def vit_assistant_answer(question, index, model, chunks, k=3):
    q_embedding = model.encode([question])
    distances, indices = index.search(q_embedding, k)

    retrieved_chunks = [chunks[i] for i in indices[0]]

    # Extract keywords from question
    keywords = [word.lower() for word in question.split() if len(word) > 3]

    relevant_sentences = []

    for chunk in retrieved_chunks:
        sentences = re.split(r'(?<=[.!?])\s+', chunk)
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in keywords):
                relevant_sentences.append(sentence.strip())

    # Fallback if nothing matches
    if not relevant_sentences:
        relevant_sentences.append(retrieved_chunks[0][:300])

    # Limit answer length
    answer = " ".join(relevant_sentences[:3])

    return answer


# -----------------------------------
# MAIN: Run VIT Assistant
# -----------------------------------
if __name__ == "__main__":
    print("🔹 Initializing VIT Assistant...")
    text = load_all_text()
    chunks = chunk_text(text)
    index, model = build_index(chunks)

    print("✅ VIT Assistant is ready!")
    print("Ask your question (Ctrl + C to exit)\n")

    while True:
        question = input("Ask VIT Assistant: ")

        answer = vit_assistant_answer(
            question, index, model, chunks
        )

        print("\nAnswer:\n")
        print(answer)
        print("\n" + "-" * 50 + "\n")

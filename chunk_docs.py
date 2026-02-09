from pypdf import PdfReader
import os

PDF_FOLDER = "data/pdfs"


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


def chunk_text(text, chunk_size=500, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


if __name__ == "__main__":
    text = load_all_text()
    chunks = chunk_text(text)

    print(f"Total chunks created: {len(chunks)}")
    print("\n--- Sample Chunk ---\n")
    print(chunks[0])

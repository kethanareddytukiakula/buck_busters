import os
from PyPDF2 import PdfReader

PDF_DIR = "data/pdfs"
OUTPUT_FILE = "data/all_text.txt"


def read_all_pdfs():
    if not os.path.exists(PDF_DIR):
        raise FileNotFoundError(f"PDF directory not found: {PDF_DIR}")

    all_text = []

    for file in os.listdir(PDF_DIR):
        if file.lower().endswith(".pdf"):
            pdf_path = os.path.join(PDF_DIR, file)
            print(f"\n--- Reading: {file} ---")

            reader = PdfReader(pdf_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    all_text.append(text)

    if not all_text:
        raise RuntimeError("No text extracted from PDFs")

    os.makedirs("data", exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n\n".join(all_text))

    print(f"\n✅ all_text.txt created at: {OUTPUT_FILE}")
    print(f"📄 Total characters: {len(''.join(all_text))}")


if __name__ == "__main__":
    read_all_pdfs()

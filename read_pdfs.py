from pypdf import PdfReader
import os

PDF_FOLDER = "data/pdfs"


def read_pdfs():
    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            file_path = os.path.join(PDF_FOLDER, file)
            print(f"\n--- Reading: {file} ---")

            reader = PdfReader(file_path)

            if len(reader.pages) == 0:
                print("No pages found in this PDF.")
                continue

            # Print text from the first page only (for testing)
            text = reader.pages[0].extract_text()

            if text:
                print(text[:500])  # first 500 characters
            else:
                print("No text extracted (this PDF may be scanned).")


if __name__ == "__main__":
    read_pdfs()

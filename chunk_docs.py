import os
import json

INPUT_FILE = "data/all_text.txt"
OUTPUT_FILE = "data/chunks.json"


def chunk_by_event(text: str):
    """
    Splits text so that each chunk corresponds to one event.
    Triggered by 'Event Name:' lines.
    """
    chunks = []
    current_chunk = []

    for line in text.splitlines():
        if line.strip().startswith("Event Name:"):
            if current_chunk:
                chunks.append("\n".join(current_chunk).strip())
                current_chunk = []
        current_chunk.append(line)

    if current_chunk:
        chunks.append("\n".join(current_chunk).strip())

    return chunks


def main():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"{INPUT_FILE} not found. Run read_pdfs.py first.")

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        full_text = f.read()

    chunks = chunk_by_event(full_text)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"✅ Created {len(chunks)} event-based chunks.")
    print("Sample chunk:\n")
    print(chunks[0])


if __name__ == "__main__":
    main()

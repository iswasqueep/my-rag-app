import os
import re
import json
import pickle
import random
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
import faiss


def set_seed(seed=42):
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    np.random.seed(seed)


set_seed(42)

CORPUS_DIR = "corpus"
DB_DIR = "faiss_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

CHUNK_SIZE = 700
CHUNK_OVERLAP = 150

os.makedirs(CORPUS_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)

print("Loading embedding model...")
model = SentenceTransformer(EMBEDDING_MODEL)


def clean_text(text: str) -> str:
    """Clean extracted text while preserving useful policy structure."""
    if not text:
        return ""

    text = text.replace("\x00", " ")

    # Remove repeated copyright/footer-like lines
    text = re.sub(r"©\s*\d{4}.*", "", text, flags=re.IGNORECASE)

    # Remove excessive whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove repeated tracking headers
    text = re.sub(r"(?i)Section\s+focus:\s*[^\n\r\.]+", "", text)
    text = re.sub(r"(?i)Paragraph\s+set\s+\d+", "", text)

    return text.strip()


def extract_pages_with_numbers(pdf_path: str) -> str:
    """Extract PDF text page by page and preserve page markers."""
    pages_data = []

    try:
        reader = PdfReader(pdf_path)

        for idx, page in enumerate(reader.pages):
            page_num = idx + 1
            page_text = page.extract_text() or ""
            page_text = clean_text(page_text)

            if page_text:
                pages_data.append(f"--- PAGE {page_num} ---\n{page_text}")

    except Exception as e:
        print(f"[ERROR] Failed to parse PDF {pdf_path}: {e}")

    return "\n\n".join(pages_data)


def extract_txt_file(file_path: str) -> str:
    """Read and clean TXT files."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return clean_text(f.read())
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="latin-1") as f:
            return clean_text(f.read())


def detect_chapter(chunk: str, current_chapter: str) -> str:
    chapter_patterns = [
        r"(Chapter\s+\d+:\s*[^\n\r\.]+)",
        r"(Policy\s+\d+:\s*[^\n\r\.]+)",
        r"(Section\s+\d+:\s*[^\n\r\.]+)",
        r"(Appendix\s+[A-Z0-9]+:\s*[^\n\r\.]+)",
    ]

    for pattern in chapter_patterns:
        match = re.search(pattern, chunk, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    return current_chapter


def detect_section(chunk: str, current_section: str) -> str:
    section_patterns = [
        r"(?i)Section\s+focus:\s*([^\n\r\.]+)",
        r"(?i)(\d+\.\d+\s+[A-Z][^\n\r]+)",
        r"(?i)([A-Z][A-Za-z\s/&-]{3,60}\s+(Policy|Standard|Procedure|Controls|Requirements|Management))",
    ]

    for pattern in section_patterns:
        match = re.search(pattern, chunk)
        if match:
            return match.group(1).strip()

    return current_section


def create_title(chapter: str, section: str, document: str) -> str:
    if chapter and section and section not in chapter:
        return f"{chapter} - {section}"

    if chapter:
        return chapter

    return document


def make_chunk_id(document: str, page: str, chunk_index: int) -> str:
    safe_doc = re.sub(r"[^a-zA-Z0-9]+", "_", document).strip("_")
    return f"{safe_doc}_p{page}_chunk{chunk_index}"


def run_ingestion():
    files = [
        f for f in os.listdir(CORPUS_DIR)
        if f.lower().endswith((".pdf", ".txt"))
    ]

    if not files:
        print(f"[ALERT] Place your policy PDF/TXT files inside the '{CORPUS_DIR}' folder.")
        return

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n# ",
            "\n## ",
            "\n### ",
            "\n\n",
            "\n",
            ". ",
            " "
        ]
    )

    all_chunks = []
    all_metadata = []

    for file_name in files:
        file_path = os.path.join(CORPUS_DIR, file_name)

        print(f"Processing file: {file_name}")

        if file_name.lower().endswith(".pdf"):
            file_content = extract_pages_with_numbers(file_path)
        else:
            file_content = extract_txt_file(file_path)

        if not file_content.strip():
            print(f"[WARNING] No extractable text found in {file_name}")
            continue

        chunks = text_splitter.split_text(file_content)

        current_page = "1"
        current_chapter = "General Policy Overview"
        current_section = "General Overview"

        for chunk_index, chunk in enumerate(chunks):
            page_match = re.findall(r"--- PAGE (\d+) ---", chunk)
            if page_match:
                current_page = page_match[-1]

            current_chapter = detect_chapter(chunk, current_chapter)
            current_section = detect_section(chunk, current_section)

            clean_chunk = re.sub(r"--- PAGE \d+ ---", "", chunk).strip()
            display_snippet = clean_text(clean_chunk)

            if len(display_snippet) < 80:
                continue

            title = create_title(current_chapter, current_section, file_name)
            chunk_id = make_chunk_id(file_name, current_page, chunk_index)

            all_chunks.append(display_snippet)

            all_metadata.append({
                "id": chunk_id,
                "document": file_name,
                "title": title,
                "chapter": current_chapter,
                "section": current_section,
                "page": current_page,
                "snippet": display_snippet,
                "content": display_snippet
            })

    if not all_chunks:
        print("[ERROR] Ingestion failed. No valid chunks were created.")
        return

    print(f"Generating embeddings for {len(all_chunks)} chunks...")

    embeddings = model.encode(
        all_chunks,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    dimension = embeddings.shape[1]

    # IndexFlatIP + normalized embeddings = cosine similarity
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, os.path.join(DB_DIR, "index.faiss"))

    with open(os.path.join(DB_DIR, "metadata.pkl"), "wb") as f:
        pickle.dump(all_metadata, f)

    config = {
        "embedding_model": EMBEDDING_MODEL,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "vector_store": "FAISS IndexFlatIP",
        "similarity": "cosine similarity via normalized embeddings",
        "document_count": len(files),
        "chunk_count": len(all_chunks)
    }

    with open(os.path.join(DB_DIR, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    print("\n[SUCCESS] Ingestion complete.")
    print(f"Documents processed: {len(files)}")
    print(f"Chunks created: {len(all_chunks)}")
    print(f"Vector DB saved to: {DB_DIR}")


if __name__ == "__main__":
    run_ingestion()
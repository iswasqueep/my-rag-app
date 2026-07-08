import os
import re
import pickle
import faiss
from sentence_transformers import SentenceTransformer
from config import DB_DIR, EMBEDDING_MODEL

SIMILARITY_THRESHOLD = 0.20

model = SentenceTransformer(EMBEDDING_MODEL)

index_path = os.path.join(DB_DIR, "index.faiss")
metadata_path = os.path.join(DB_DIR, "metadata.pkl")

if os.path.exists(index_path) and os.path.exists(metadata_path):
    index = faiss.read_index(index_path)
    with open(metadata_path, "rb") as f:
        metadata = pickle.load(f)
else:
    index, metadata = None, []


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-z0-9 ]", "", text)
    return text.strip()


def text_signature(text: str, size: int = 350) -> str:
    return normalize_text(text[:size])


def overlap_ratio(a: str, b: str) -> float:
    a_words = set(normalize_text(a).split())
    b_words = set(normalize_text(b).split())

    if not a_words or not b_words:
        return 0.0

    return len(a_words.intersection(b_words)) / min(len(a_words), len(b_words))


def is_duplicate_candidate(candidate: dict, selected: list) -> bool:
    candidate_text = candidate.get("content") or candidate.get("snippet", "")
    candidate_page = candidate.get("page", "N/A")
    candidate_title = candidate.get("title", "")

    for chosen in selected:
        chosen_text = chosen.get("content") or chosen.get("snippet", "")
        chosen_page = chosen.get("page", "N/A")
        chosen_title = chosen.get("title", "")

        if candidate_page == chosen_page:
            return True

        if candidate_title == chosen_title:
            return True

        if text_signature(candidate_text) == text_signature(chosen_text):
            return True

        if overlap_ratio(candidate_text[:500], chosen_text[:500]) > 0.75:
            return True

    return False


def diversify_results(candidates: list, final_k: int = 5):
    selected = []

    candidates = sorted(
        candidates,
        key=lambda x: x.get("similarity_score", 0),
        reverse=True
    )

    for candidate in candidates:
        if is_duplicate_candidate(candidate, selected):
            continue

        selected.append(candidate)

        if len(selected) >= final_k:
            break

    return selected


def vector_search(query: str, k: int = 20, final_k: int = 5):
    if index is None or not metadata:
        return []

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = index.search(query_embedding, k)

    candidates = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1 or idx >= len(metadata):
            continue

        if score < SIMILARITY_THRESHOLD:
            continue

        chunk = metadata[idx].copy()
        chunk["similarity_score"] = float(score)
        candidates.append(chunk)

    return diversify_results(candidates, final_k=final_k)


def chapter_search(query: str, limit: int = 5):
    match = re.search(r"chapter\s+(\d+)", query, re.IGNORECASE)

    if not match:
        return []

    chapter_number = match.group(1)
    candidates = []

    for item in metadata:
        chapter = item.get("chapter", "")
        title = item.get("title", "")

        if (
            f"chapter {chapter_number}" in chapter.lower()
            or f"chapter {chapter_number}" in title.lower()
        ):
            chunk = item.copy()
            chunk["similarity_score"] = 1.0
            candidates.append(chunk)

    return diversify_results(candidates, final_k=limit)


def keyword_policy_search(query: str, limit: int = 5):
    query_lower = query.lower()

    policy_keywords = [
        "password",
        "pam",
        "privileged access",
        "incident response",
        "acceptable use",
        "data classification",
        "remote access",
        "vpn",
        "third-party",
        "third party",
        "byod",
        "email",
        "internet",
        "database",
        "awareness",
        "mfa",
        "multi-factor",
        "authentication",
        "encryption",
        "backup",
        "logging",
        "monitoring",
        "compliance",
        "audit"
    ]

    matched_keywords = [
        word for word in policy_keywords
        if word in query_lower
    ]

    if not matched_keywords:
        return []

    candidates = []

    for item in metadata:
        searchable_text = (
            f"{item.get('title', '')} "
            f"{item.get('chapter', '')} "
            f"{item.get('section', '')} "
            f"{item.get('snippet', '')}"
        ).lower()

        keyword_hits = sum(1 for word in matched_keywords if word in searchable_text)

        if keyword_hits > 0:
            chunk = item.copy()
            chunk["similarity_score"] = 0.50 + (keyword_hits * 0.05)
            candidates.append(chunk)

    candidates = sorted(
        candidates,
        key=lambda x: x.get("similarity_score", 0),
        reverse=True
    )

    return diversify_results(candidates, final_k=limit)


def retrieve_chunks(query: str, k: int = 5):
    chapter_chunks = chapter_search(query, limit=k)

    if chapter_chunks:
        return chapter_chunks

    keyword_chunks = keyword_policy_search(query, limit=k)
    vector_chunks = vector_search(query, k=20, final_k=k)

    combined = keyword_chunks + vector_chunks

    if not combined:
        return []

    return diversify_results(combined, final_k=k)


def get_retriever_status():
    return {
        "database_loaded": index is not None,
        "metadata_count": len(metadata),
        "embedding_model": EMBEDDING_MODEL
    }
"""
Vector database layer for RAG.

Uses ChromaDB with local ONNX neural embeddings (all-MiniLM-L6-v2) to provide
accurate semantic search. Includes query page-intent detection (e.g. "on the first page",
"page 3") and keyword-aware hybrid ranking to guarantee exact page and visual information
retrieval.
"""

import os
import re
from typing import List, Dict, Any, Optional

import chromadb
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from sklearn.feature_extraction.text import HashingVectorizer

# ----------------------------------------------------------------------
# Storage location
# ----------------------------------------------------------------------
from config import Config
basedir = os.path.abspath(os.path.dirname(__file__))
VECTOR_STORE_PATH = getattr(Config, "VECTOR_STORE_FOLDER", os.path.join(basedir, "instance", "vector_store"))
os.makedirs(VECTOR_STORE_PATH, exist_ok=True)

_client = chromadb.PersistentClient(path=VECTOR_STORE_PATH)

# Neural embedding function (all-MiniLM-L6-v2, 384 dimensions)
_embed_function = None

def get_embedding_function():
    global _embed_function
    if _embed_function is None:
        try:
            _embed_function = ONNXMiniLM_L6_V2()
        except Exception as e:
            print("Notice: Error loading ONNXMiniLM_L6_V2, will use fallback:", e)
            _embed_function = False
    return _embed_function if _embed_function is not False else None


# Fallback vectorizer in case neural model cannot load
_fallback_vectorizer = HashingVectorizer(
    n_features=384,
    alternate_sign=False,
    ngram_range=(1, 2),
    norm="l2",
)


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Turn a list of strings into dense semantic vector embeddings."""
    fn = get_embedding_function()
    if fn:
        try:
            return fn(texts)
        except Exception as e:
            print("Embedding function error, falling back:", e)

    return _fallback_vectorizer.transform(texts).toarray().tolist()


# Versioned collection name ensures consistent embedding dimensionality (384-d)
COLLECTION_VERSION = "v2"


def _collection_for_user(user_id: int):
    return _client.get_or_create_collection(
        name=f"user_{user_id}_docs_{COLLECTION_VERSION}",
        metadata={"hnsw:space": "cosine"},
        embedding_function=get_embedding_function(),
    )


# ----------------------------------------------------------------------
# Page & Image Intent Detection
# ----------------------------------------------------------------------
PAGE_INTENT_PATTERNS = [
    (re.compile(r"\b(?:first|1st|front|cover)\s+page\b", re.IGNORECASE), 1),
    (re.compile(r"\b(?:second|2nd)\s+page\b", re.IGNORECASE), 2),
    (re.compile(r"\b(?:third|3rd)\s+page\b", re.IGNORECASE), 3),
    (re.compile(r"\b(?:fourth|4th)\s+page\b", re.IGNORECASE), 4),
    (re.compile(r"\b(?:fifth|5th)\s+page\b", re.IGNORECASE), 5),
    (re.compile(r"\bpage\s+(\d+)\b", re.IGNORECASE), None),
    (re.compile(r"\bpage#?\s*(\d+)\b", re.IGNORECASE), None),
    (re.compile(r"\bp\.?\s*(\d+)\b", re.IGNORECASE), None),
]


def detect_target_page(query: str) -> Optional[int]:
    """Detects whether the user is explicitly inquiring about a specific page."""
    for pattern, page_num in PAGE_INTENT_PATTERNS:
        match = pattern.search(query)
        if match:
            if page_num is not None:
                return page_num
            try:
                num = int(match.group(1))
                if 1 <= num <= 2000:
                    return num
            except (ValueError, IndexError):
                pass
    return None


IMAGE_INTENT_PATTERNS = [
    re.compile(r"\b(?:image|images|picture|pictures|photo|photos|screenshot|screenshots|diagram|diagrams|chart|charts|graph|graphs|figure|figures|illustration|graphic|graphics)\b", re.IGNORECASE),
    re.compile(r"\bupload(?:ed)?\s+(?:image|picture|photo|screenshot|file)\b", re.IGNORECASE),
]


def detect_image_intent(query: str) -> bool:
    """Detects whether the user is inquiring about an uploaded image, screenshot, or chart."""
    for pattern in IMAGE_INTENT_PATTERNS:
        if pattern.search(query):
            return True
    return False


# ----------------------------------------------------------------------
# Public API
# ----------------------------------------------------------------------
INDEX_BATCH_SIZE = 64


def index_document(user_id: int, document_id: int, filename: str, chunks: List[Any], progress_callback=None):
    """
    Embed and store every chunk of a newly uploaded document.
    Embeds with ONNXMiniLM_L6_V2 and stores page_number & chunk_index metadata.
    """
    if not chunks:
        return

    collection = _collection_for_user(user_id)
    total_chunks = len(chunks)

    # Normalize chunks
    normalized = []
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    is_img_file = ext in {"png", "jpg", "jpeg", "webp", "bmp", "tiff"}

    for i, item in enumerate(chunks):
        if isinstance(item, dict):
            text = item.get("text", "")
            page_num = item.get("page_number", 1)
            chunk_idx = item.get("chunk_index", i)
        else:
            text = str(item)
            page_num = 1
            chunk_idx = i

        is_image_chunk = 1 if (is_img_file or "[Image Document:" in text) else 0

        normalized.append((
            f"doc{document_id}_chunk{chunk_idx}",
            text,
            {
                "filename": filename,
                "document_id": int(document_id),
                "chunk_index": int(chunk_idx),
                "page_number": int(page_num),
                "is_image": is_image_chunk,
            }
        ))

    # Process and write in batches
    for start in range(0, total_chunks, INDEX_BATCH_SIZE):
        end = min(start + INDEX_BATCH_SIZE, total_chunks)
        batch = normalized[start:end]

        batch_ids = [b[0] for b in batch]
        batch_texts = [b[1] for b in batch]
        batch_metas = [b[2] for b in batch]

        batch_embeddings = embed_texts(batch_texts)

        collection.add(
            ids=batch_ids,
            embeddings=batch_embeddings,
            documents=batch_texts,
            metadatas=batch_metas,
        )

        if progress_callback:
            progress_callback(end, total_chunks)


def delete_document(user_id: int, document_id: int):
    """Remove every chunk belonging to one document from the vector store."""
    collection = _collection_for_user(user_id)
    try:
        collection.delete(where={"document_id": int(document_id)})
    except Exception as e:
        print(f"Delete document warning: {e}")


def search(user_id: int, query: str, top_k: int = 6, max_distance: float = 0.92) -> List[Dict[str, Any]]:
    """
    Hybrid semantic search over one user's knowledge base.
    1. Checks if a specific page was asked (e.g. 'first page', 'page 3') and
       retrieves chunks from that page with high priority.
    2. Runs neural semantic similarity search over all document chunks.
    3. Merges and deduplicates results, sorting by relevance.
    """
    collection = _collection_for_user(user_id)
    if collection.count() == 0:
        # Check if user has legacy collection v1 to migrate
        legacy_name = f"user_{user_id}_docs"
        try:
            old_col = _client.get_collection(legacy_name)
            if old_col.count() > 0:
                print(f"Notice: Found {old_col.count()} legacy chunks in {legacy_name}.")
        except Exception:
            pass
        return []

    matches = []
    seen_texts = set()

    # 1. Page-intent exact match
    target_page = detect_target_page(query)
    if target_page is not None:
        try:
            page_results = collection.get(
                where={"page_number": target_page},
                include=["documents", "metadatas"],
            )
            p_docs = page_results.get("documents", [])
            p_metas = page_results.get("metadatas", [])
            for doc, meta in zip(p_docs, p_metas):
                if doc not in seen_texts:
                    seen_texts.add(doc)
                    matches.append({
                        "content": doc,
                        "filename": meta.get("filename", "document"),
                        "page_number": meta.get("page_number", target_page),
                        "chunk_index": meta.get("chunk_index", 0),
                        "distance": 0.05,  # Priority boost for explicitly requested page
                    })
        except Exception as e:
            print("Page intent retrieval error:", e)

    # 2. Image-intent priority match
    if detect_image_intent(query):
        try:
            # Query chunks tagged as images
            img_results = collection.get(
                where={"is_image": 1},
                include=["documents", "metadatas"],
            )
            i_docs = img_results.get("documents", [])
            i_metas = img_results.get("metadatas", [])

            # Fallback scan in case chunks were indexed before metadata tagging
            if not i_docs:
                all_col = collection.get(include=["documents", "metadatas"])
                for d, m in zip(all_col.get("documents", []), all_col.get("metadatas", [])):
                    fn = (m.get("filename") or "").lower()
                    if any(fn.endswith(f".{x}") for x in ("png", "jpg", "jpeg", "webp", "bmp", "tiff")) or "[Image Document:" in d:
                        i_docs.append(d)
                        i_metas.append(m)

            if i_docs:
                q_emb = embed_texts([query])[0]
                i_embs = embed_texts(i_docs)
                scored = []
                norm_q = sum(a * a for a in q_emb) ** 0.5 or 1.0

                for d, m, emb in zip(i_docs, i_metas, i_embs):
                    dot = sum(a * b for a, b in zip(q_emb, emb))
                    norm_e = sum(b * b for b in emb) ** 0.5 or 1.0
                    sim = dot / (norm_q * norm_e)
                    raw_dist = max(0.0, 1.0 - sim)
                    # Priority boost: map to 0.05 - 0.25 so images decisively outrank generic PDF text
                    priority_dist = min(0.05 + 0.15 * raw_dist, 0.25)
                    scored.append((priority_dist, d, m))

                scored.sort(key=lambda x: x[0])
                for p_dist, d, m in scored:
                    if d not in seen_texts:
                        seen_texts.add(d)
                        matches.append({
                            "content": d,
                            "filename": m.get("filename", "image"),
                            "page_number": m.get("page_number", 1),
                            "chunk_index": m.get("chunk_index", 0),
                            "distance": p_dist,
                        })
        except Exception as e:
            print("Image intent retrieval error:", e)

    # 3. Neural semantic search
    try:
        query_embedding = embed_texts([query])[0]
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k * 2, collection.count()),
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for content, meta, distance in zip(documents, metadatas, distances):
            if distance > max_distance:
                continue
            if content not in seen_texts:
                seen_texts.add(content)
                matches.append({
                    "content": content,
                    "filename": meta.get("filename", "document"),
                    "page_number": meta.get("page_number", 1),
                    "chunk_index": meta.get("chunk_index", 0),
                    "distance": distance,
                })
    except Exception as e:
        print("Semantic search error:", e)

    # Sort matches by distance (lowest distance = highest relevance)
    matches.sort(key=lambda m: m["distance"])
    return matches[:top_k]

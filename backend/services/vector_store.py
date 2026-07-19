"""Local FAISS vector store with a JSON document registry — no external DB.

The FAISS index and a `documents.json` registry are persisted under
`vector_store_dir` so the whole knowledge base survives a server restart.
All access is funneled through the process-wide singleton returned by
`get_vector_store()`.
"""
import json
import logging
import threading
from datetime import datetime, timezone
from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from config import get_settings
from services.embedding_service import get_embeddings

logger = logging.getLogger(__name__)

_INDEX_DIRNAME = "faiss_index"


class VectorStoreService:
    """Thread-safe wrapper around a single local FAISS index + registry."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._lock = threading.Lock()
        self._store: Optional[FAISS] = None
        self._registry_path = self._settings.vector_store_dir / "documents.json"
        self._registry: dict[str, dict] = {}
        self._load()

    # -- persistence ----------------------------------------------------
    def _load(self) -> None:
        index_dir = self._settings.vector_store_dir / _INDEX_DIRNAME
        if index_dir.exists():
            try:
                self._store = FAISS.load_local(
                    str(index_dir),
                    get_embeddings(),
                    allow_dangerous_deserialization=True,
                )
            except Exception:
                logger.exception("Failed to load existing FAISS index; starting fresh.")
                self._store = None

        if self._registry_path.exists():
            self._registry = json.loads(self._registry_path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        if self._store is not None:
            self._store.save_local(str(self._settings.vector_store_dir / _INDEX_DIRNAME))
        self._registry_path.write_text(
            json.dumps(self._registry, indent=2, default=str), encoding="utf-8"
        )

    # -- mutations --------------------------------------------------------
    def add_document(self, doc_id: str, filename: str, chunks: list[Document]) -> tuple[int, int]:
        """Embed `chunks`, add them to the index under `doc_id`, and persist.

        Returns (chunk_count, word_count) for the caller's response payload.
        """
        ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
        for chunk in chunks:
            chunk.metadata["document_id"] = doc_id

        word_count = sum(len(c.page_content.split()) for c in chunks)

        with self._lock:
            if self._store is None:
                self._store = FAISS.from_documents(chunks, get_embeddings(), ids=ids)
            else:
                self._store.add_documents(chunks, ids=ids)

            self._registry[doc_id] = {
                "id": doc_id,
                "filename": filename,
                "status": "ready",
                "chunk_count": len(chunks),
                "word_count": word_count,
                "uploaded_at": datetime.now(timezone.utc).isoformat(),
                "chunk_ids": ids,
            }
            self._save()

        return len(chunks), word_count

    def mark_failed(self, doc_id: str, filename: str, error: str) -> None:
        with self._lock:
            self._registry[doc_id] = {
                "id": doc_id,
                "filename": filename,
                "status": "failed",
                "chunk_count": 0,
                "word_count": 0,
                "uploaded_at": datetime.now(timezone.utc).isoformat(),
                "chunk_ids": [],
                "error": error,
            }
            self._save()

    def delete_document(self, doc_id: str) -> bool:
        with self._lock:
            entry = self._registry.pop(doc_id, None)
            if entry is None:
                return False
            ids = entry.get("chunk_ids") or []
            if self._store is not None and ids:
                self._store.delete(ids)
                if not self._registry:  # index now empty; drop it entirely
                    self._store = None
            self._save()
            return True

    # -- reads --------------------------------------------------------------
    def list_documents(self) -> list[dict]:
        return list(self._registry.values())

    def is_empty(self) -> bool:
        return self._store is None

    def similarity_search(self, query: str, k: int) -> list[tuple[Document, float]]:
        """Top-k similarity search, converting FAISS's L2 distance into a
        0-1 similarity score (higher = more similar) for display."""
        if self._store is None:
            return []
        results = self._store.similarity_search_with_score(query, k=k)
        return [(doc, 1.0 / (1.0 + score)) for doc, score in results]


_service: Optional[VectorStoreService] = None
_service_lock = threading.Lock()


def get_vector_store() -> VectorStoreService:
    """Return the process-wide singleton VectorStoreService."""
    global _service
    if _service is None:
        with _service_lock:
            if _service is None:
                _service = VectorStoreService()
    return _service

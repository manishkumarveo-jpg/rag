"""POST /upload — validate, save, and index one or more documents.

Each file is processed independently and reported independently: one corrupt
or oversized file in a batch doesn't fail the others.
"""
import logging

from fastapi import APIRouter, File, UploadFile

from config import get_settings
from models.schemas import DocumentStatus, UploadResponse, UploadResult
from services.chunking import split_documents
from services.document_loader import load_document
from services.vector_store import get_vector_store
from utils.file_utils import new_document_id, sanitize_filename, validate_extension, validate_size

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload(files: list[UploadFile] = File(...)) -> UploadResponse:
    settings = get_settings()
    store = get_vector_store()
    results: list[UploadResult] = []

    for file in files:
        filename = sanitize_filename(file.filename or "file")
        doc_id = new_document_id()
        try:
            validate_extension(filename)
            content = await validate_size(file)

            dest = settings.upload_dir / f"{doc_id}_{filename}"
            dest.write_bytes(content)

            documents = load_document(dest, filename)
            chunks = split_documents(documents)
            chunk_count, word_count = store.add_document(doc_id, filename, chunks)

            results.append(
                UploadResult(
                    id=doc_id,
                    filename=filename,
                    status=DocumentStatus.READY,
                    chunk_count=chunk_count,
                    word_count=word_count,
                )
            )
        except Exception as exc:
            logger.exception("Failed to process upload '%s'", filename)
            store.mark_failed(doc_id, filename, str(exc))
            results.append(
                UploadResult(
                    id=doc_id,
                    filename=filename,
                    status=DocumentStatus.FAILED,
                    error=str(exc),
                )
            )

    return UploadResponse(results=results)

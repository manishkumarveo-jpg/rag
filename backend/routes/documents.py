"""GET /documents and DELETE /documents/{id} — manage the local index.

GET isn't in the original endpoint list but is required for the sidebar to
show "Uploaded Documents" and "Document Status" on page load/refresh.
"""
from fastapi import APIRouter, HTTPException

from models.schemas import DeleteResponse, DocumentInfo
from services.vector_store import get_vector_store

router = APIRouter()


@router.get("/documents", response_model=list[DocumentInfo])
async def list_documents() -> list[DocumentInfo]:
    store = get_vector_store()
    return [DocumentInfo(**entry) for entry in store.list_documents()]


@router.delete("/documents/{document_id}", response_model=DeleteResponse)
async def delete_document(document_id: str) -> DeleteResponse:
    store = get_vector_store()
    deleted = store.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found.")
    return DeleteResponse(id=document_id, deleted=True)

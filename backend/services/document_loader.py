"""Load raw text out of uploaded documents into LangChain Document objects."""
from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document


def load_document(path: Path, filename: str) -> list[Document]:
    """Dispatch to the right LangChain loader based on file extension.

    Every returned Document carries `source` (the original filename) and a
    1-indexed `page` in its metadata so answers can later be cited back to a
    specific page.
    """
    ext = path.suffix.lower()

    if ext == ".pdf":
        docs = PyPDFLoader(str(path)).load()
    elif ext == ".docx":
        docs = Docx2txtLoader(str(path)).load()
    elif ext in (".txt", ".md"):
        docs = TextLoader(str(path), encoding="utf-8").load()
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    if not docs or not any(d.page_content.strip() for d in docs):
        raise ValueError("No extractable text found in the document.")

    for doc in docs:
        doc.metadata["source"] = filename
        raw_page = doc.metadata.get("page")
        doc.metadata["page"] = (raw_page + 1) if isinstance(raw_page, int) else 1

    return docs

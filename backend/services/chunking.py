"""Split loaded documents into overlapping chunks ready for embedding."""
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import get_settings


def split_documents(documents: list[Document]) -> list[Document]:
    """Chunk documents with RecursiveCharacterTextSplitter (size/overlap from
    config) and tag each chunk with its position (`chunk_index`) so citations
    can point back to "chunk 3 of document X"."""
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    chunks = splitter.split_documents(documents)
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
    return chunks

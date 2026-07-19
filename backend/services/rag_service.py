"""The RAG pipeline: retrieve chunks, ground the prompt, ask Groq.

Retrieval is done via `vectorstore.similarity_search_with_score` rather than
the `as_retriever()` wrapper, because the required Source Citations feature
needs the raw similarity score per chunk — the standard retriever interface
doesn't surface that. The prompt/LLM call itself is a LangChain
`RunnableSequence` built with LCEL (`PROMPT | llm`).
"""
from collections.abc import Iterator

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate

from config import get_settings
from models.schemas import SourceCitation
from services.groq_service import get_llm
from services.vector_store import get_vector_store

NO_ANSWER_MESSAGE = "I couldn't find that information in the uploaded documents."

PROMPT = PromptTemplate.from_template(
    """You are an AI assistant specialized in answering questions using provided documents.

Rules:
Only answer from the provided context.
Never hallucinate.
Never make assumptions.
If the answer cannot be found, reply exactly:
"I couldn't find that information in the uploaded documents."
Always cite the source document.

Context:
{context}

Question:
{question}

Answer:"""
)

RetrievedChunk = tuple[Document, float]


def retrieve(question: str, top_k: int | None = None) -> list[RetrievedChunk]:
    """Embed the query and run similarity search against the FAISS index."""
    settings = get_settings()
    store = get_vector_store()
    return store.similarity_search(question, k=top_k or settings.top_k)


def build_context(chunks: list[RetrievedChunk]) -> str:
    """Render retrieved chunks into the `{context}` block, tagged by source
    document and page so the model can (and must) cite them."""
    parts = [
        f"[Source: {doc.metadata.get('source')}, page {doc.metadata.get('page')}]\n{doc.page_content}"
        for doc, _score in chunks
    ]
    return "\n\n".join(parts)


def to_sources(chunks: list[RetrievedChunk]) -> list[SourceCitation]:
    return [
        SourceCitation(
            document_name=doc.metadata.get("source", "unknown"),
            document_id=doc.metadata.get("document_id", ""),
            page=doc.metadata.get("page", 1),
            chunk_index=doc.metadata.get("chunk_index", 0),
            text=doc.page_content[:500],
            similarity_score=round(score, 4),
        )
        for doc, score in chunks
    ]


def answer_question(question: str, top_k: int | None = None) -> tuple[str, list[SourceCitation]]:
    """Run the full pipeline (non-streaming) and return (answer, sources)."""
    chunks = retrieve(question, top_k)
    if not chunks:
        return NO_ANSWER_MESSAGE, []

    chain = PROMPT | get_llm()
    result = chain.invoke({"context": build_context(chunks), "question": question})
    return result.content, to_sources(chunks)


def stream_answer_tokens(context: str, question: str) -> Iterator[str]:
    """Yield answer tokens as they stream from Groq for an already-built context."""
    chain = PROMPT | get_llm()
    for piece in chain.stream({"context": context, "question": question}):
        if piece.content:
            yield piece.content

# RAG Chatbot Prototype

Ask questions about your own documents. Answers come only from what you
uploaded — if it's not in the documents, the assistant says so instead of
guessing. No database: FAISS index + a JSON registry, both on local disk.

## Stack

- **Backend**: FastAPI, LangChain, langchain-groq, FAISS, local HuggingFace embeddings.
- **Frontend**: Next.js 15, React, TypeScript, Tailwind, streaming chat UI.

## 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # then fill in GROQ_API_KEY
uvicorn app:app --reload
```

Backend runs at `http://localhost:8000`. First upload will download the
embedding model (BAAI/bge-m3, falls back to all-MiniLM-L6-v2 automatically
if that fails to load).

## 2. Frontend

```bash
cd frontend
npm install
copy .env.local.example .env.local
npm run dev
```

Frontend runs at `http://localhost:3000`.

## Usage

1. Drag a PDF/DOCX/TXT/MD file onto the sidebar (or click to browse).
2. Wait for it to show "Ready".
3. Ask a question in the chat box. The answer streams in, followed by the
   source chunks (document, page, chunk index, similarity score) it was
   grounded in.
4. Delete a document from the sidebar to remove it from the index.

## Notes

- `GROQ_API_KEY` is required for chat; uploads/indexing work without it.
- Everything is stored under `backend/uploads/` and `backend/vector_store/` —
  delete those folders to reset the whole knowledge base.

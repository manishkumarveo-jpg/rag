FROM python:3.12-slim

WORKDIR /app

# libmagic is needed by `unstructured`'s file-type detection.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the embedding model at build time so a cold container start
# never has to fetch it from the internet before serving its first request.
# Must match EMBEDDING_MODEL in render.yaml / .env.
ARG EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
RUN python -c "from langchain_huggingface import HuggingFaceEmbeddings; HuggingFaceEmbeddings(model_name='${EMBEDDING_MODEL}')"

COPY . .

# Render assigns $PORT at runtime; bind to it rather than a fixed port.
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]

FROM python:3.12-slim

WORKDIR /app

# libmagic is needed by `unstructured`'s file-type detection.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# CPU-only torch build: no bundled CUDA libraries, which meaningfully
# shrinks both the image and runtime memory footprint on a CPU-only host
# like Render's free tier. Installed before requirements.txt so pip's
# resolver sees the constraint already satisfied and doesn't pull the
# full (CUDA-enabled) default build in as a dependency of sentence-transformers.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the embedding model at build time so a cold container start
# never has to fetch it from the internet before serving its first request.
# Must match EMBEDDING_MODEL in render.yaml / .env.
ARG EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
RUN python -c "from langchain_huggingface import HuggingFaceEmbeddings; HuggingFaceEmbeddings(model_name='${EMBEDDING_MODEL}')"

COPY . .

# Render assigns $PORT at runtime; bind to it rather than a fixed port.
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]

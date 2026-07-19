"""Small filesystem/validation helpers used by the upload pipeline."""
import re
import uuid
from pathlib import Path

from fastapi import UploadFile

from config import get_settings

_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]")


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from a client filename."""
    name = Path(filename).name
    name = _SAFE_CHARS.sub("_", name)
    return name or "file"


def new_document_id() -> str:
    return uuid.uuid4().hex


def validate_extension(filename: str) -> str:
    """Return the lowercase extension if supported, else raise ValueError."""
    ext = Path(filename).suffix.lower()
    settings = get_settings()
    if ext not in settings.allowed_extensions:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(settings.allowed_extensions)}"
        )
    return ext


async def validate_size(file: UploadFile) -> bytes:
    """Read the full upload into memory while enforcing size/emptiness limits."""
    settings = get_settings()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    content = await file.read()
    if len(content) == 0:
        raise ValueError("Uploaded file is empty.")
    if len(content) > max_bytes:
        raise ValueError(f"File exceeds the {settings.max_file_size_mb}MB limit.")
    return content

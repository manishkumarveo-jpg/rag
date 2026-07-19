"""POST /chat and POST /chat/stream — ask questions against the indexed documents.

/chat matches the exact spec contract ({"message"} -> {"answer","sources"}).
/chat/stream is a Server-Sent Events endpoint used by the frontend for the
ChatGPT-style typing effect: it emits `token` events as Groq streams the
answer, then one final `done` event carrying the source citations (which
are only known once retrieval has happened).
"""
import json
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from models.schemas import ChatRequest, ChatResponse
from services.groq_service import GroqNotConfiguredError
from services.rag_service import (
    NO_ANSWER_MESSAGE,
    answer_question,
    build_context,
    retrieve,
    stream_answer_tokens,
    to_sources,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        answer, sources = answer_question(request.message, request.top_k)
    except GroqNotConfiguredError as exc:
        return ChatResponse(answer=str(exc), sources=[])
    except Exception:
        logger.exception("Chat request failed")
        return ChatResponse(
            answer="Something went wrong while generating a response. Please try again.",
            sources=[],
        )
    return ChatResponse(answer=answer, sources=sources)


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    async def event_generator():
        try:
            chunks = retrieve(request.message, request.top_k)
            if not chunks:
                yield f"data: {json.dumps({'type': 'token', 'content': NO_ANSWER_MESSAGE})}\n\n"
                yield f"data: {json.dumps({'type': 'done', 'sources': []})}\n\n"
                return

            context = build_context(chunks)
            for token in stream_answer_tokens(context, request.message):
                yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"

            sources = [s.model_dump() for s in to_sources(chunks)]
            yield f"data: {json.dumps({'type': 'done', 'sources': sources}, default=str)}\n\n"
        except GroqNotConfiguredError as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
        except Exception:
            logger.exception("Streaming chat failed")
            yield (
                "data: "
                + json.dumps({"type": "error", "message": "Something went wrong while generating a response."})
                + "\n\n"
            )

    return StreamingResponse(event_generator(), media_type="text/event-stream")

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from task4_backend.app.auth import verify_api_key
from task4_backend.app.config import ALLOWED_ORIGINS
from task4_backend.app.database import InMemoryDatabase
from task4_backend.app.dependencies import get_database
from task4_backend.app.llm_service import llm_service
from task4_backend.app.models import (
    ChatRequest,
    ChatResponse,
    MessageResponse,
    SessionCreateResponse,
)

AuthDependency = Annotated[str, Depends(verify_api_key)]

DatabaseDependency = Annotated[
    InMemoryDatabase,
    Depends(get_database),
]


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        content_length = request.headers.get("content-length")

        if content_length:
            try:
                size = int(content_length)
            except ValueError:
                return JSONResponse(
                    status_code=400,
                    content={
                        "success": False,
                        "error": "Invalid Content-Length header.",
                    },
                )

            if size > 2 * 1024 * 1024:
                return JSONResponse(
                    status_code=413,
                    content={
                        "success": False,
                        "error": "Request body is too large.",
                    },
                )

        return await call_next(request)


app = FastAPI(
    title="Week 5 LLM Chat API",
    version="1.0.0",
)

app.add_middleware(RequestSizeLimitMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "x-api-key"],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": str(exc.detail),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": "Request validation failed.",
            "details": exc.errors(),
        },
    )


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post(
    "/sessions",
    response_model=SessionCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_session(
    _: AuthDependency,
    db: DatabaseDependency,
):
    session_id = db.create_session()

    return SessionCreateResponse(
        session_id=session_id,
    )


@app.post(
    "/sessions/{session_id}/chat",
    response_model=ChatResponse,
)
async def chat(
    session_id: str,
    request: ChatRequest,
    _: AuthDependency,
    db: DatabaseDependency,
):
    if not db.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found.",
        )

    db.add_message(
        session_id,
        "user",
        request.message,
    )

    messages = db.get_messages(session_id)

    try:
        assistant_message = await llm_service.generate_response(messages)
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Gemini service is temporarily unavailable.",
        ) from error

    saved_message = db.add_message(
        session_id,
        "assistant",
        assistant_message,
    )

    return ChatResponse(
        session_id=session_id,
        user_message=request.message,
        assistant_message=assistant_message,
        created_at=saved_message["created_at"],
    )


@app.get(
    "/sessions/{session_id}/messages",
    response_model=list[MessageResponse],
)
async def get_session_messages(
    session_id: str,
    _: AuthDependency,
    db: DatabaseDependency,
):
    if not db.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found.",
        )

    return db.get_messages(session_id)

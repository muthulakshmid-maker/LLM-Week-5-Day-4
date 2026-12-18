import uuid
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai import Client
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from database import get_db
from dependencies import get_settings, verify_api_key
from llm_client import get_llm_client

app = FastAPI(title="Gemini Chat API")


@app.get("/health")
async def health():
    return {"status": "healthy"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]

    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    error_codes = {
        404: "not_found",
        413: "payload_too_large",
        502: "upstream_error",
    }

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": error_codes.get(exc.status_code, "http_error"),
            "detail": exc.detail,
            "request_id": getattr(request.state, "request_id", "unknown"),
        },
    )


class ChatRequest(BaseModel):
    message: str


SESSIONS = {"session123": "Arun"}


@app.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    user: Annotated[dict, Depends(verify_api_key)],
):
    if session_id not in SESSIONS:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return {
        "session_id": session_id,
        "user": SESSIONS[session_id],
        "authenticated_user": user["username"],
    }


@app.post("/chat")
async def chat(
    request: ChatRequest,
    client: Annotated[Client, Depends(get_llm_client)],
    db: Annotated[object, Depends(get_db)],
    settings: Annotated[dict, Depends(get_settings)],
    user: Annotated[dict, Depends(verify_api_key)],
):
    """Generate an AI response asynchronously."""

    if len(request.message) > 1000:
        raise HTTPException(
            status_code=413,
            detail="Message is too long",
        )

    try:
        response = await client.aio.models.generate_content(
            model=settings["model"],
            contents=request.message,
        )

        return {
            "message": request.message,
            "response": response.text,
            "model": settings["model"],
            "user": user["username"],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Gemini service is temporarily unavailable",
        ) from exc

    try:
        response = await client.aio.models.generate_content(
            model=settings["model"],
            contents=request.message,
        )

        return {
            "message": request.message,
            "response": response.text,
            "model": settings["model"],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Gemini service is temporarily unavailable",
        ) from exc

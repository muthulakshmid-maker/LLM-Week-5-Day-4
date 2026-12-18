import secrets
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException

from config import MODEL, USER1_API_KEY, USER2_API_KEY
from database import DatabaseSession, get_db


@lru_cache(maxsize=1)
def get_settings():
    return {"model": MODEL, "app_name": "Gemini Chat API"}


async def verify_api_key(
    db: Annotated[DatabaseSession, Depends(get_db)],
    x_api_key: Annotated[str | None, Header()] = None,
):
    """Validate API key and identify the user."""

    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is missing",
        )

    valid_key = False

    for configured_key in (USER1_API_KEY, USER2_API_KEY):
        if configured_key and secrets.compare_digest(x_api_key, configured_key):
            valid_key = True

    if not valid_key:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key",
        )

    user = db.get_user_by_key(x_api_key)

    if user is None:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key",
        )

    db.increment_request_count(user["key_hash"])

    return {
        "username": user["username"],
        "request_count": user["request_count"] + 1,
    }

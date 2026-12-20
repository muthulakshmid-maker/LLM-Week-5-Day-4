import secrets

from fastapi import Header, HTTPException, status

from task4_backend.app.config import API_KEY


def verify_api_key(
    x_api_key: str | None = Header(default=None),
) -> str:
    if x_api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required.",
        )

    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key.",
        )

    return x_api_key

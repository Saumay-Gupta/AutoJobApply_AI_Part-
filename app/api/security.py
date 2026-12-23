import os
import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(api_key: str | None = Security(api_key_header)):
    expected = os.getenv("API_KEY")

    # Fail closed: a missing API_KEY must not leave the API open
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="API_KEY is not configured on the server."
        )

    if not api_key or not secrets.compare_digest(
        api_key.encode(), expected.encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )

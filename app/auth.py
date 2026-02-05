from fastapi import Header, HTTPException, status

from utils.config import get_env, settings


def require_api_key(x_api_key: str | None = Header(default=None, alias="x-api-key")) -> None:
    expected = get_env(settings.API_KEY_ENV)
    if expected is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": {"code": "server_not_configured", "message": "API key is not configured"}},
        )

    if x_api_key is None or x_api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": {"code": "unauthorized", "message": "Invalid API key"}},
        )

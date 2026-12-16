from fastapi import HTTPException, Request, status

from app.config import get_settings


def get_allowed_origins() -> set[str]:

    settings = get_settings()

    scheme = (
        "https"
        if settings.app_https_enabled
        else "http"
    )

    port = settings.app_port

    return {
        f"{scheme}://127.0.0.1:{port}",
        f"{scheme}://localhost:{port}",
    }


def require_login_request(request: Request) -> None:

    settings = get_settings()

    if (
        settings.app_https_enabled
        and request.url.scheme != "https"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HTTPS is required.",
        )

    origin = request.headers.get("Origin")

    if origin not in get_allowed_origins():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid request origin.",
        )

    content_type = (
        request.headers.get("Content-Type", "")
        .split(";", 1)[0]
        .strip()
        .lower()
    )

    if content_type != "application/json":
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported content type.",
        )

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.security.resource_limits import ResourceLimitError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:

        return JSONResponse(
            status_code=422,
            content={
                "detail": "Invalid request data."
            },
            headers={
                "Cache-Control": "no-store"
            },
        )

    @app.exception_handler(ResourceLimitError)
    async def resource_limit_handler(
        request: Request,
        exc: ResourceLimitError,
    ) -> JSONResponse:

        return JSONResponse(
            status_code=429,
            content={
                "detail": str(exc),
                "error_code": "RESOURCE_LIMIT_EXCEEDED",
                "retry_after": exc.retry_after,
            },
            headers={
                "Retry-After": str(exc.retry_after),
                "Cache-Control": "no-store",
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:

        logger.error(
            "Unexpected application error: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=500,
            content={
                "detail": "An internal server error occurred."
            },
            headers={
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "no-referrer",
                "Permissions-Policy": (
                    "camera=(), microphone=(), geolocation=()"
                ),
                "Content-Security-Policy": (
                    "default-src 'self'; "
                    "script-src 'self'; "
                    "style-src 'self'; "
                    "img-src 'self' data:; "
                    "connect-src 'self'; "
                    "font-src 'self'; "
                    "object-src 'none'; "
                    "base-uri 'self'; "
                    "frame-ancestors 'none'; "
                    "form-action 'self'"
                ),
            },
        )

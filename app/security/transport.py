from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings


class HTTPSRequiredMiddleware(BaseHTTPMiddleware):

    async def dispatch(
        self,
        request: Request,
        call_next,
    ) -> Response:

        settings = get_settings()

        if (
            settings.app_https_enabled
            and request.url.scheme != "https"
        ):
            return JSONResponse(
                status_code=403,
                content={
                    "detail": "HTTPS is required."
                },
                headers={
                    "Cache-Control": "no-store"
                },
            )

        return await call_next(request)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.errors import register_error_handlers
from app.api.health import router as health_router
from app.api.tickets import router as tickets_router
from app.config import PROJECT_ROOT, get_settings
from app.database.connection import initialize_database
from app.security.alerts import record_security_alert
from app.security.authentication_limits import AuthenticationLimiter
from app.security.headers import SecurityHeadersMiddleware
from app.security.resource_limits import ChatResourceLimiter
from app.security.sessions import cleanup_expired_sessions
from app.security.transport import HTTPSRequiredMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    cleanup_expired_sessions()

    yield


def create_app(
    *,
    security_alert_recorder=None,
) -> FastAPI:

    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        debug=False,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[
            "127.0.0.1",
            "localhost",
        ],
    )

    application.add_middleware(
        HTTPSRequiredMiddleware
    )

    application.add_middleware(
        SecurityHeadersMiddleware
    )

    register_error_handlers(application)

    application.include_router(health_router)

    application.include_router(auth_router)

    application.include_router(chat_router)

    application.include_router(tickets_router)

    application.mount(
        "/static",
        StaticFiles(
            directory=str(
                PROJECT_ROOT / "app" / "static"
            )
        ),
        name="static",
    )

    @application.get("/")
    def home():

        return FileResponse(
            path=(
                PROJECT_ROOT
                / "app"
                / "templates"
                / "index.html"
            ),
            media_type="text/html",
        )

    application.state.chat_resource_limiter = ChatResourceLimiter()

    application.state.authentication_limiter = AuthenticationLimiter()

    application.state.security_alert_recorder = (
        security_alert_recorder
    )

    return application


app = create_app(
    security_alert_recorder=record_security_alert
)
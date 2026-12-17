
import secrets
from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)

from app.config import get_settings
from app.security.audit import record_security_event
from app.security.sessions import (
    SessionContext,
    get_session,
)


def get_current_session(
    request: Request,
) -> SessionContext:

    settings = get_settings()

    token = request.cookies.get(
        settings.session_cookie_name
    )

    session = get_session(token)

    if session is None:
        record_security_event(
            event_type="authorization.denied",
            outcome="denied",
            resource_type="endpoint",
            resource_id=request.url.path,
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    return session


def require_admin(
    session: Annotated[
        SessionContext,
        Depends(get_current_session),
    ],
) -> SessionContext:

    if session.user.role != "admin":
        record_security_event(
            event_type="authorization.denied",
            outcome="denied",
            actor_user_id=session.user.user_id,
            resource_type="endpoint",
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return session


def require_csrf(
    request: Request,
    session: Annotated[
        SessionContext,
        Depends(get_current_session),
    ],
) -> SessionContext:

    supplied_token = request.headers.get(
        "X-CSRF-Token"
    )

    if (
        not supplied_token
        or len(supplied_token) > 128
        or not supplied_token.isascii()
    ):
        record_security_event(
            event_type="csrf.denied",
            outcome="denied",
            actor_user_id=session.user.user_id,
            resource_type="endpoint",
            resource_id=request.url.path,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token.",
        )

    if not secrets.compare_digest(
        supplied_token,
        session.csrf_token,
    ):
        record_security_event(
            event_type="csrf.denied",
            outcome="denied",
            actor_user_id=session.user.user_id,
            resource_type="endpoint",
            resource_id=request.url.path,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token.",
        )

    return session


def set_session_cookie(
    response: Response,
    token: str,
) -> None:

    settings = get_settings()

    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_ttl_seconds,
        httponly=True,
        secure=(
            settings.app_https_enabled
            or settings.session_cookie_secure
        ),
        samesite="strict",
        path="/",
    )


def clear_session_cookie(
    response: Response,
) -> None:

    settings = get_settings()

    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        httponly=True,
        secure=(
            settings.app_https_enabled
            or settings.session_cookie_secure
        ),
        samesite="strict",
    )

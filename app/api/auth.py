import hashlib
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)

from app.api.schemas import LoginRequest
from app.config import get_settings
from app.database.users import authenticate_user
from app.security.audit import record_security_event
from app.security.authentication import (
    clear_session_cookie,
    get_current_session,
    require_csrf,
    set_session_cookie,
)
from app.security.request_validation import (
    require_login_request,
)
from app.security.resource_limits import ResourceLimitError
from app.security.sessions import (
    SessionContext,
    create_session,
    delete_session,
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)


def session_information(
    session: SessionContext,
) -> dict:

    return {
        "authenticated": True,
        "user": {
            "user_id": session.user.user_id,
            "role": session.user.role,
        },
        "csrf_token": session.csrf_token,
        "expires_at": session.expires_at,
    }


@router.post(
    "/login",
    dependencies=[Depends(require_login_request)],
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
) -> dict:

    source_ip = (
        request.client.host
        if request.client is not None
        else "unknown"
    )

    try:
        user = request.app.state.authentication_limiter.authenticate(
            username=payload.username,
            source_ip=source_ip,
            verifier=lambda: authenticate_user(
                payload.username,
                payload.password,
            ),
        )

    except ResourceLimitError:
        recorder = getattr(
            request.app.state,
            "security_alert_recorder",
            None,
        )

        if recorder is not None:
            source_hash = hashlib.sha256(
                source_ip.encode("utf-8")
            ).hexdigest()

            recorder(
                alert_type="authentication.brute_force_suspected",
                severity="high",
                source_event="authentication.rate_limit",
                resource_type="source_ip_sha256",
                resource_id=source_hash,
            )

        raise


    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    settings = get_settings()

    previous_token = request.cookies.get(
        settings.session_cookie_name
    )

    if previous_token:

        delete_session(previous_token)

    try:

        created_session = create_session(user)

        record_security_event(
            event_type="authentication.login",
            outcome="success",
            actor_user_id=user.user_id,
        )

    except PermissionError as exc:

        record_security_event(
            event_type="authentication.login",
            outcome="failure",
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        ) from exc

    set_session_cookie(
        response,
        created_session.token,
    )

    return session_information(
        created_session.context
    )


@router.get("/me")
def current_user(
    session: Annotated[
        SessionContext,
        Depends(get_current_session),
    ],
) -> dict:

    return session_information(session)


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    session: Annotated[
        SessionContext,
        Depends(require_csrf),
    ],
) -> dict:

    settings = get_settings()

    token = request.cookies.get(
        settings.session_cookie_name
    )

    delete_session(token)

    record_security_event(
        event_type="authentication.logout",
        outcome="success",
        actor_user_id=session.user.user_id,
    )

    clear_session_cookie(response)

    return {
        "authenticated": False,
        "message": "Logged out successfully.",
    }

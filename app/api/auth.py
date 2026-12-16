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
from app.security.authentication import (
    clear_session_cookie,
    get_current_session,
    require_csrf,
    set_session_cookie,
)
from app.security.request_validation import (
    require_login_request,
)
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

    user = request.app.state.authentication_limiter.authenticate(
        username=payload.username,
        source_ip=source_ip,
        verifier=lambda: authenticate_user(
            payload.username,
            payload.password,
        ),
    )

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

    except PermissionError as exc:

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

    clear_session_cookie(response)

    return {
        "authenticated": False,
        "message": "Logged out successfully.",
    }
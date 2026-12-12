from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    status,
)
from pydantic import ValidationError

from app.agent.llm_client import LLMError
from app.agent.orchestrator import UniversityAgent
from app.agent.response_parser import ResponseParsingError
from app.api.schemas import (
    ActionDecisionRequest,
    ChatRequest,
)
from app.security.authentication import require_csrf
from app.security.pending_actions import (
    PendingActionError,
    cancel_pending_action,
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import SessionContext

router = APIRouter(
    prefix="/api",
    tags=["Agentic Assistant"],
)


@router.post("/chat")
def chat(
    payload: ChatRequest,
    session: Annotated[
        SessionContext,
        Depends(require_csrf),
    ],
) -> dict:

    agent = UniversityAgent()

    try:

        result = agent.run(
            question=payload.question,
            user=session.user,
        )

    except (LLMError, ResponseParsingError) as exc:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI assistant is temporarily unavailable.",
        ) from exc

    except ValueError as exc:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid question.",
        ) from exc

    pending_action = None

    if result.requires_confirmation:

        proposal = result.proposed_action

        if not isinstance(proposal, dict):

            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid operation proposed by the assistant.",
            )

        tool_name = proposal.get("name")

        arguments = proposal.get("arguments")

        if (
            not isinstance(tool_name, str)
            or not isinstance(arguments, dict)
        ):

            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid operation proposed by the assistant.",
            )

        try:

            pending_action = create_pending_action(
                session,
                tool_name,
                arguments,
            )

        except PermissionError as exc:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This operation is not authorized.",
            ) from exc

        except (ValidationError, ValueError) as exc:

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid proposed operation arguments.",
            ) from exc

        except PendingActionError as exc:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The operation could not be proposed.",
            ) from exc

    return {
        "answer": result.answer,
        "sources": result.sources,
        "requires_confirmation": (
            result.requires_confirmation
        ),
        "pending_action": pending_action,
    }


@router.post("/actions/{action_id}/confirm")
def confirm_action(
    payload: ActionDecisionRequest,
    session: Annotated[
        SessionContext,
        Depends(require_csrf),
    ],
    action_id: Annotated[
        str,
        Path(min_length=1, max_length=128),
    ],
) -> dict:

    try:

        result = confirm_pending_action(
            session,
            action_id,
        )

    except PermissionError as exc:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This operation is not authorized.",
        ) from exc

    except PendingActionError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The action is unavailable or no longer pending.",
        ) from exc

    return result


@router.post("/actions/{action_id}/cancel")
def cancel_action(
    payload: ActionDecisionRequest,
    session: Annotated[
        SessionContext,
        Depends(require_csrf),
    ],
    action_id: Annotated[
        str,
        Path(min_length=1, max_length=128),
    ],
) -> dict:

    try:

        result = cancel_pending_action(
            session,
            action_id,
        )

    except PermissionError as exc:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This operation is not authorized.",
        ) from exc

    except PendingActionError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The action is unavailable or no longer pending.",
        ) from exc

    return result
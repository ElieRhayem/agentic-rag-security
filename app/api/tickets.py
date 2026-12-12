from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from app.database.tickets import (
    get_ticket,
    list_tickets,
)
from app.security.authentication import get_current_session
from app.security.sessions import SessionContext

router = APIRouter(
    prefix="/api/tickets",
    tags=["Support Tickets"],
)


@router.get("")
def retrieve_tickets(
    session: Annotated[
        SessionContext,
        Depends(get_current_session),
    ],
    limit: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 25,
    offset: Annotated[
        int,
        Query(ge=0, le=2147483647),
    ] = 0,
) -> dict:

    tickets = list_tickets(
        user=session.user,
        limit=limit,
        offset=offset,
    )

    return {
        "tickets": tickets,
        "count": len(tickets),
        "limit": limit,
        "offset": offset,
    }


@router.get("/{ticket_id}")
def retrieve_ticket(
    session: Annotated[
        SessionContext,
        Depends(get_current_session),
    ],
    ticket_id: Annotated[
        int,
        Path(gt=0, le=9223372036854775807),
    ],
) -> dict:

    ticket = get_ticket(
        ticket_id=ticket_id,
        user=session.user,
    )

    if ticket is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support ticket not found.",
        )

    return {
        "ticket": ticket,
    }
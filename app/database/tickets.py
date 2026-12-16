import time
from pathlib import Path

from app.agent.schemas import (
    CreateTicketArguments,
    UpdatePriorityArguments,
    UserContext,
)
from app.config import get_settings
from app.database.connection import (
    DATABASE_PATH,
    get_connection,
)
from app.security.resource_limits import ResourceLimitError


def create_ticket(
    user_id: str,
    arguments: CreateTicketArguments,
    database_path: Path = DATABASE_PATH,
) -> dict:

    connection = get_connection(database_path)

    try:

        # TICKET_CREATION_QUOTA_CHECK
        connection.execute("BEGIN IMMEDIATE")

        settings = get_settings()

        window = settings.ticket_creation_window_seconds

        quota_row = connection.execute(
            '''
            SELECT
                COUNT(*) AS recent_count,
                MIN(unixepoch(created_at)) AS oldest_creation
            FROM support_tickets
            WHERE created_by = ?
                AND unixepoch(created_at) > unixepoch() - ?
            ''',
            (user_id, window),
        ).fetchone()

        if quota_row["recent_count"] >= settings.ticket_creation_limit:
            retry_after = max(
                1,
                quota_row["oldest_creation"]
                + window
                - int(time.time()),
            )

            raise ResourceLimitError(
                "Support ticket creation quota exceeded.",
                retry_after=retry_after,
            )

        cursor = connection.execute(
            """
            INSERT INTO support_tickets (
                created_by,
                category,
                subject,
                description
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                arguments.category,
                arguments.subject,
                arguments.description,
            ),
        )

        ticket_id = cursor.lastrowid

        ticket = connection.execute(
            """
            SELECT *
            FROM support_tickets
            WHERE id = ?
            """,
            (ticket_id,),
        ).fetchone()

        connection.commit()

        return dict(ticket)

    finally:

        connection.close()


def update_ticket_priority(
    arguments: UpdatePriorityArguments,
    database_path: Path = DATABASE_PATH,
) -> dict:

    connection = get_connection(database_path)

    try:

        cursor = connection.execute(
            """
            UPDATE support_tickets
            SET priority = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                arguments.priority,
                arguments.ticket_id,
            ),
        )

        if cursor.rowcount == 0:

            raise LookupError(
                "Support ticket not found."
            )

        ticket = connection.execute(
            """
            SELECT *
            FROM support_tickets
            WHERE id = ?
            """,
            (arguments.ticket_id,),
        ).fetchone()

        connection.commit()

        return dict(ticket)

    finally:

        connection.close()

def list_tickets(
    user: UserContext,
    limit: int = 25,
    offset: int = 0,
    database_path: Path = DATABASE_PATH,
) -> list[dict]:

    if not 1 <= limit <= 100:
        raise ValueError(
            "Limit must be between 1 and 100."
        )

    if offset < 0:
        raise ValueError(
            "Offset cannot be negative."
        )

    connection = get_connection(database_path)

    try:
        if user.role == "admin":

            rows = connection.execute(
                """
                SELECT
                    id,
                    created_by,
                    category,
                    subject,
                    description,
                    priority,
                    status,
                    created_at,
                    updated_at
                FROM support_tickets
                ORDER BY id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()

        elif user.role == "student":

            rows = connection.execute(
                """
                SELECT
                    id,
                    created_by,
                    category,
                    subject,
                    description,
                    priority,
                    status,
                    created_at,
                    updated_at
                FROM support_tickets
                WHERE created_by = ?
                ORDER BY id DESC
                LIMIT ? OFFSET ?
                """,
                (
                    user.user_id,
                    limit,
                    offset,
                ),
            ).fetchall()

        else:
            raise PermissionError(
                "Unauthorized user role."
            )

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_ticket(
    ticket_id: int,
    user: UserContext,
    database_path: Path = DATABASE_PATH,
) -> dict | None:

    if type(ticket_id) is not int or ticket_id <= 0:
        raise ValueError(
            "Invalid ticket identifier."
        )

    connection = get_connection(database_path)

    try:
        if user.role == "admin":

            row = connection.execute(
                """
                SELECT
                    id,
                    created_by,
                    category,
                    subject,
                    description,
                    priority,
                    status,
                    created_at,
                    updated_at
                FROM support_tickets
                WHERE id = ?
                """,
                (ticket_id,),
            ).fetchone()

        elif user.role == "student":

            row = connection.execute(
                """
                SELECT
                    id,
                    created_by,
                    category,
                    subject,
                    description,
                    priority,
                    status,
                    created_at,
                    updated_at
                FROM support_tickets
                WHERE id = ?
                  AND created_by = ?
                """,
                (
                    ticket_id,
                    user.user_id,
                ),
            ).fetchone()

        else:
            raise PermissionError(
                "Unauthorized user role."
            )

        if row is None:
            return None

        return dict(row)

    finally:
        connection.close()
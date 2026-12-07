from pathlib import Path

from app.agent.schemas import (
    CreateTicketArguments,
    UpdatePriorityArguments,
)
from app.database.connection import (
    DATABASE_PATH,
    get_connection,
)


def create_ticket(
    user_id: str,
    arguments: CreateTicketArguments,
    database_path: Path = DATABASE_PATH,
) -> dict:

    connection = get_connection(database_path)

    try:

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
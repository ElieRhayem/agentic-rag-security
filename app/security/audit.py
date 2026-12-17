
import logging
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from app.database.connection import DATABASE_PATH

logger = logging.getLogger(__name__)

ALLOWED_OUTCOMES = {
    "success",
    "failure",
    "denied",
    "cancelled",
}

ALLOWED_EVENTS = {
    "authentication.login",
    "authentication.logout",
    "session.created",
    "session.deleted",
    "authorization.denied",
    "csrf.denied",
    "action.proposed",
    "action.confirmed",
    "action.cancelled",
    "action.failed",
    "knowledge.integrity_failure",
}


def record_security_event(
    event_type: str,
    outcome: str,
    actor_user_id: str | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    database_path: Path = DATABASE_PATH,
) -> None:
    """Persist a security event without recording credentials or content."""

    if event_type not in ALLOWED_EVENTS:
        raise ValueError("Unsupported security event.")

    if outcome not in ALLOWED_OUTCOMES:
        raise ValueError("Unsupported security outcome.")

    timestamp = datetime.now(UTC).isoformat()

    connection = sqlite3.connect(
        str(database_path),
        timeout=10,
    )

    try:
        connection.execute(
            """
            INSERT INTO security_audit_events (
                occurred_at,
                event_type,
                outcome,
                actor_user_id,
                resource_type,
                resource_id
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                event_type,
                outcome,
                actor_user_id,
                resource_type,
                resource_id,
            ),
        )

        connection.commit()

    finally:
        connection.close()

    logger.info(
        "Security event recorded",
        extra={
            "security_event": {
                "occurred_at": timestamp,
                "event_type": event_type,
                "outcome": outcome,
                "actor_user_id": actor_user_id,
                "resource_type": resource_type,
                "resource_id": resource_id,
            }
        },
    )

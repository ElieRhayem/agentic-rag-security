
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.database.connection import DATABASE_PATH, get_connection

logger = logging.getLogger(__name__)

ALERT_SEVERITIES = {
    "medium",
    "high",
    "critical",
}

ALERT_TYPES = {
    "authentication.brute_force_suspected",
    "authorization.denied",
    "knowledge.integrity_failure",
}


def record_security_alert(
    alert_type: str,
    severity: str,
    source_event: str,
    actor_user_id: str | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    database_path: Path = DATABASE_PATH,
) -> int:
    """Persist a security alert without storing credentials or sensitive content."""

    if alert_type not in ALERT_TYPES:
        raise ValueError("Unsupported security alert type.")

    if severity not in ALERT_SEVERITIES:
        raise ValueError("Unsupported alert severity.")

    if not source_event:
        raise ValueError("Source event is required.")

    timestamp = datetime.now(UTC)
    timestamp_text = timestamp.isoformat()
    cutoff = (timestamp - timedelta(minutes=5)).isoformat()

    connection = get_connection(database_path)

    try:
        # Avoid repeatedly generating the same open alert.
        if resource_id is not None:
            existing = connection.execute(
                """
                SELECT id
                FROM security_alerts
                WHERE alert_type = ?
                  AND resource_id = ?
                  AND status = 'open'
                  AND occurred_at >= ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (alert_type, resource_id, cutoff),
            ).fetchone()

            if existing is not None:
                return int(existing["id"])

        cursor = connection.execute(
            """
            INSERT INTO security_alerts (
                occurred_at,
                alert_type,
                severity,
                source_event,
                actor_user_id,
                resource_type,
                resource_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp_text,
                alert_type,
                severity,
                source_event,
                actor_user_id,
                resource_type,
                resource_id,
            ),
        )

        alert_id = cursor.lastrowid
        connection.commit()

    finally:
        connection.close()

    logger.warning(
        "Security alert generated",
        extra={
            "security_alert": {
                "alert_id": alert_id,
                "alert_type": alert_type,
                "severity": severity,
                "source_event": source_event,
                "actor_user_id": actor_user_id,
                "resource_type": resource_type,
                "resource_id": resource_id,
            }
        },
    )

    return int(alert_id)

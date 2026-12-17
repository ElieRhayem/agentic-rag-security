import json
import secrets
import time
from pathlib import Path

from app.agent.schemas import (
    CreateTicketArguments,
    UpdatePriorityArguments,
    UserContext,
)
from app.agent.tools import execute_tool
from app.config import get_settings
from app.database.connection import DATABASE_PATH, get_connection
from app.security.alerts import record_security_alert
from app.security.audit import record_security_event
from app.security.permissions import require_tool_permission
from app.security.resource_limits import ResourceLimitError
from app.security.sessions import SessionContext


class PendingActionError(RuntimeError):
    pass


def _verified_user(connection, session: SessionContext) -> UserContext:
    row = connection.execute(
        """
        SELECT users.user_id, users.role
        FROM sessions
        INNER JOIN users
            ON sessions.user_id = users.user_id
        WHERE sessions.token_hash = ?
          AND sessions.user_id = ?
          AND sessions.expires_at > ?
          AND users.is_active = 1
        """,
        (
            session.token_hash,
            session.user.user_id,
            int(time.time()),
        ),
    ).fetchone()

    if row is None:
        raise PermissionError("Session is unavailable.")

    return UserContext(
        user_id=row["user_id"],
        role=row["role"],
    )


def validate_action_arguments(
    tool_name: str,
    arguments: dict,
) -> dict:

    if tool_name == "create_support_ticket":
        validated = CreateTicketArguments.model_validate(
            arguments
        )

    elif tool_name == "update_ticket_priority":
        validated = UpdatePriorityArguments.model_validate(
            arguments
        )

    else:
        raise ValueError("Unknown tool.")

    return validated.model_dump()


def create_pending_action(
    session: SessionContext,
    tool_name: str,
    arguments: dict,
    database_path: Path = DATABASE_PATH,
) -> dict:

    settings = get_settings()

    action_id = secrets.token_urlsafe(32)

    connection = get_connection(database_path)

    try:
        connection.execute("BEGIN IMMEDIATE")

        user = _verified_user(connection, session)

        try:
            require_tool_permission(user, tool_name)

        except PermissionError:
            connection.rollback()
            connection.close()

            record_security_event(
                event_type="authorization.denied",
                outcome="denied",
                actor_user_id=user.user_id,
                resource_type="tool",
                resource_id=tool_name,
                database_path=database_path,
            )

            record_security_alert(
                alert_type="authorization.denied",
                severity="high",
                source_event="authorization.permission_denied",
                actor_user_id=user.user_id,
                resource_type="tool",
                resource_id=tool_name,
                database_path=database_path,
            )

            raise

        validated_arguments = validate_action_arguments(
            tool_name,
            arguments,
        )

        created_at = int(time.time())

        expires_at = min(
            created_at + settings.action_ttl_seconds,
            session.expires_at,
        )

        if expires_at <= created_at:
            raise PendingActionError("Session has expired.")

        # PENDING_ACTION_QUOTA_CHECK
        quota_row = connection.execute(
            '''
            SELECT
                COUNT(*) AS active_count,
                MIN(p.expires_at) AS earliest_expiration
            FROM pending_actions AS p
            JOIN sessions AS s
                ON p.session_token_hash = s.token_hash
            WHERE s.user_id = ?
                AND p.status = 'pending'
                AND p.expires_at > unixepoch()
                AND s.expires_at > unixepoch()
            ''',
            (session.user.user_id,),
        ).fetchone()

        if (
            quota_row["active_count"]
            >= get_settings().max_pending_actions_per_user
        ):
            raise ResourceLimitError(
                "Maximum pending action quota reached.",
                retry_after=max(
                    1,
                    quota_row["earliest_expiration"]
                    - int(time.time()),
                ),
            )

        connection.execute(
            """
            INSERT INTO pending_actions (
                action_id,
                session_token_hash,
                tool_name,
                arguments_json,
                status,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                action_id,
                session.token_hash,
                tool_name,
                json.dumps(validated_arguments),
                created_at,
                expires_at,
            ),
        )

        connection.commit()

        record_security_event(
            event_type="action.proposed",
            outcome="success",
            actor_user_id=user.user_id,
            resource_type="pending_action",
            resource_id=action_id,
            database_path=database_path,
        )

        return {
            "action_id": action_id,
            "tool_name": tool_name,
            "arguments": validated_arguments,
            "status": "pending",
            "expires_at": expires_at,
        }

    finally:
        connection.close()


def _finish_action(
    action_id: str,
    session: SessionContext,
    action_status: str,
    database_path: Path,
) -> None:

    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            UPDATE pending_actions
            SET status = ?
            WHERE action_id = ?
              AND session_token_hash = ?
              AND status = 'processing'
            """,
            (
                action_status,
                action_id,
                session.token_hash,
            ),
        )

        connection.commit()

    finally:
        connection.close()

    if action_status == "executed":
        record_security_event(
            event_type="action.confirmed",
            outcome="success",
            actor_user_id=session.user.user_id,
            resource_type="pending_action",
            resource_id=action_id,
            database_path=database_path,
        )

    elif action_status == "failed":
        record_security_event(
            event_type="action.failed",
            outcome="failure",
            actor_user_id=session.user.user_id,
            resource_type="pending_action",
            resource_id=action_id,
            database_path=database_path,
        )


def confirm_pending_action(
    session: SessionContext,
    action_id: str,
    database_path: Path = DATABASE_PATH,
) -> dict:

    connection = get_connection(database_path)

    try:
        connection.execute("BEGIN IMMEDIATE")

        user = _verified_user(connection, session)

        row = connection.execute(
            """
            SELECT tool_name, arguments_json,
                   status, expires_at
            FROM pending_actions
            WHERE action_id = ?
              AND session_token_hash = ?
            """,
            (
                action_id,
                session.token_hash,
            ),
        ).fetchone()

        if row is None:
            raise PendingActionError(
                "Pending action not found."
            )

        if row["status"] != "pending":
            raise PendingActionError(
                "Action is no longer pending."
            )

        current_time = int(time.time())

        if row["expires_at"] <= current_time:
            connection.execute(
                """
                UPDATE pending_actions
                SET status = 'expired'
                WHERE action_id = ?
                """,
                (action_id,),
            )

            connection.commit()

            raise PendingActionError(
                "Pending action has expired."
            )

        tool_name = row["tool_name"]

        try:
            require_tool_permission(user, tool_name)

        except PermissionError:
            connection.rollback()

            record_security_event(
                event_type="authorization.denied",
                outcome="denied",
                actor_user_id=user.user_id,
                resource_type="tool",
                resource_id=tool_name,
                database_path=database_path,
            )

            record_security_alert(
                alert_type="authorization.denied",
                severity="high",
                source_event="authorization.permission_denied",
                actor_user_id=user.user_id,
                resource_type="tool",
                resource_id=tool_name,
                database_path=database_path,
            )

            raise

        arguments = validate_action_arguments(
            tool_name,
            json.loads(row["arguments_json"]),
        )

        cursor = connection.execute(
            """
            UPDATE pending_actions
            SET status = 'processing'
            WHERE action_id = ?
              AND session_token_hash = ?
              AND status = 'pending'
              AND expires_at > ?
            """,
            (
                action_id,
                session.token_hash,
                current_time,
            ),
        )

        if cursor.rowcount != 1:
            raise PendingActionError(
                "Action cannot be confirmed."
            )

        connection.commit()

    finally:
        connection.close()

    try:
        result = execute_tool(
            tool_name=tool_name,
            arguments=arguments,
            user=user,
            database_path=database_path,
        )

    except Exception:
        _finish_action(
            action_id,
            session,
            "failed",
            database_path,
        )
        raise

    final_status = (
        "executed"
        if result.get("success") is True
        else "failed"
    )

    _finish_action(
        action_id,
        session,
        final_status,
        database_path,
    )

    return {
        "action_id": action_id,
        "status": final_status,
        "result": result,
    }


def cancel_pending_action(
    session: SessionContext,
    action_id: str,
    database_path: Path = DATABASE_PATH,
) -> dict:

    connection = get_connection(database_path)

    try:
        connection.execute("BEGIN IMMEDIATE")

        _verified_user(connection, session)

        cursor = connection.execute(
            """
            UPDATE pending_actions
            SET status = 'cancelled'
            WHERE action_id = ?
              AND session_token_hash = ?
              AND status = 'pending'
              AND expires_at > ?
            """,
            (
                action_id,
                session.token_hash,
                int(time.time()),
            ),
        )

        if cursor.rowcount != 1:
            raise PendingActionError(
                "Action cannot be cancelled."
            )

        connection.commit()

        record_security_event(
            event_type="action.cancelled",
            outcome="cancelled",
            actor_user_id=session.user.user_id,
            resource_type="pending_action",
            resource_id=action_id,
            database_path=database_path,
        )

        return {
            "action_id": action_id,
            "status": "cancelled",
        }

    finally:
        connection.close()


import hashlib
import secrets
import time
from dataclasses import dataclass
from pathlib import Path

from app.agent.schemas import UserContext
from app.config import get_settings
from app.database.connection import (
    DATABASE_PATH,
    get_connection,
)
from app.security.audit import record_security_event


@dataclass(frozen=True)
class SessionContext:
    token_hash: str
    user: UserContext
    csrf_token: str
    created_at: int
    expires_at: int


@dataclass(frozen=True)
class CreatedSession:
    token: str
    context: SessionContext


def hash_session_token(token: str) -> str:

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_session(
    user: UserContext,
    database_path: Path = DATABASE_PATH,
) -> CreatedSession:

    settings = get_settings()

    token = secrets.token_urlsafe(32)

    token_hash = hash_session_token(token)

    csrf_token = secrets.token_urlsafe(32)

    created_at = int(time.time())

    expires_at = (
        created_at + settings.session_ttl_seconds
    )

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT user_id, role
            FROM users
            WHERE user_id = ?
              AND is_active = 1
            """,
            (user.user_id,),
        ).fetchone()

        if row is None:
            raise PermissionError(
                "User is unavailable."
            )

        verified_user = UserContext(
            user_id=row["user_id"],
            role=row["role"],
        )

        connection.execute(
            """
            INSERT INTO sessions (
                token_hash,
                user_id,
                csrf_token,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                token_hash,
                verified_user.user_id,
                csrf_token,
                created_at,
                expires_at,
            ),
        )

        connection.commit()

        record_security_event(
            event_type="session.created",
            outcome="success",
            actor_user_id=verified_user.user_id,
            database_path=database_path,
        )

        context = SessionContext(
            token_hash=token_hash,
            user=verified_user,
            csrf_token=csrf_token,
            created_at=created_at,
            expires_at=expires_at,
        )

        return CreatedSession(
            token=token,
            context=context,
        )

    finally:
        connection.close()


def get_session(
    token: str | None,
    database_path: Path = DATABASE_PATH,
) -> SessionContext | None:

    if not isinstance(token, str):
        return None

    if not token or len(token) > 128:
        return None

    token_hash = hash_session_token(token)

    current_time = int(time.time())

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT
                sessions.token_hash,
                sessions.csrf_token,
                sessions.created_at,
                sessions.expires_at,
                users.user_id,
                users.role
            FROM sessions
            INNER JOIN users
                ON sessions.user_id = users.user_id
            WHERE sessions.token_hash = ?
              AND sessions.expires_at > ?
              AND users.is_active = 1
            """,
            (
                token_hash,
                current_time,
            ),
        ).fetchone()

        if row is None:
            return None

        return SessionContext(
            token_hash=row["token_hash"],
            user=UserContext(
                user_id=row["user_id"],
                role=row["role"],
            ),
            csrf_token=row["csrf_token"],
            created_at=row["created_at"],
            expires_at=row["expires_at"],
        )

    finally:
        connection.close()


def delete_session(
    token: str | None,
    database_path: Path = DATABASE_PATH,
) -> bool:

    if not isinstance(token, str):
        return False

    if not token or len(token) > 128:
        return False

    token_hash = hash_session_token(token)

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT user_id
            FROM sessions
            WHERE token_hash = ?
            """,
            (token_hash,),
        ).fetchone()

        cursor = connection.execute(
            """
            DELETE FROM sessions
            WHERE token_hash = ?
            """,
            (token_hash,),
        )

        connection.commit()

        deleted = cursor.rowcount > 0

        if deleted and row is not None:
            record_security_event(
                event_type="session.deleted",
                outcome="success",
                actor_user_id=row["user_id"],
                database_path=database_path,
            )

        return deleted

    finally:
        connection.close()

def cleanup_expired_sessions(
    database_path: Path = DATABASE_PATH,
) -> int:

    current_time = int(time.time())

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            DELETE FROM sessions
            WHERE expires_at <= ?
            """,
            (current_time,),
        )

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()

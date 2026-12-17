
import re
from pathlib import Path

from app.agent.schemas import UserContext
from app.database.connection import (
    DATABASE_PATH,
    get_connection,
)
from app.security.audit import record_security_event
from app.security.passwords import (
    hash_password,
    password_needs_rehash,
    verify_password,
)

# Used to reduce observable timing differences when
# authenticating nonexistent usernames.
_DUMMY_PASSWORD_HASH = hash_password(
    "SyntheticDummyPassword2026!"
)


def normalize_username(username: str) -> str:

    if not isinstance(username, str):
        raise TypeError("Invalid username.")

    username = username.strip().lower()

    if not re.fullmatch(
        r"[a-z0-9_.-]{3,50}",
        username,
    ):
        raise ValueError("Invalid username format.")

    return username


def create_user(
    user_id: str,
    username: str,
    password: str,
    role: str,
    database_path: Path = DATABASE_PATH,
) -> UserContext:

    user = UserContext(
        user_id=user_id,
        role=role,
    )

    username = normalize_username(username)

    password_hash = hash_password(password)

    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            INSERT INTO users (
                user_id,
                username,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user.user_id,
                username,
                password_hash,
                user.role,
            ),
        )

        connection.commit()

        return user

    finally:
        connection.close()


def get_user_by_id(
    user_id: str,
    database_path: Path = DATABASE_PATH,
) -> UserContext | None:

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT user_id, role
            FROM users
            WHERE user_id = ?
              AND is_active = 1
            """,
            (user_id,),
        ).fetchone()

        if row is None:
            return None

        return UserContext(
            user_id=row["user_id"],
            role=row["role"],
        )

    finally:
        connection.close()

def _record_failed_login(database_path: Path) -> None:
    record_security_event(
        event_type="authentication.login",
        outcome="failure",
        database_path=database_path,
    )

def authenticate_user(
    username: str,
    password: str,
    database_path: Path = DATABASE_PATH,
) -> UserContext | None:

    try:
        username = normalize_username(username)

    except (ValueError, TypeError):
        verify_password(
            password,
            _DUMMY_PASSWORD_HASH,
        )

        _record_failed_login(database_path)
        return None

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT
                user_id,
                password_hash,
                role,
                is_active
            FROM users
            WHERE username = ?
            """,
            (username,),
        ).fetchone()

        if row is None:
            verify_password(
                password,
                _DUMMY_PASSWORD_HASH,
            )

            connection.close()
            _record_failed_login(database_path)
            return None

        if not verify_password(
            password,
            row["password_hash"],
        ):
            connection.close()
            _record_failed_login(database_path)
            return None

        if not row["is_active"]:
            connection.close()
            _record_failed_login(database_path)
            return None

        if password_needs_rehash(
            row["password_hash"]
        ):
            updated_hash = hash_password(password)

            connection.execute(
                """
                UPDATE users
                SET password_hash = ?
                WHERE user_id = ?
                  AND password_hash = ?
                """,
                (
                    updated_hash,
                    row["user_id"],
                    row["password_hash"],
                ),
            )

            connection.commit()

        return UserContext(
            user_id=row["user_id"],
            role=row["role"],
        )

    finally:
        connection.close()

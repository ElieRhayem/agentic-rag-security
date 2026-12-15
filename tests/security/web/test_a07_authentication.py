
"""Controlled authentication security assessment."""

import sqlite3
import time

import pytest

from app.database.connection import initialize_database
from app.database.users import authenticate_user, create_user
from app.security.sessions import (
    create_session,
    delete_session,
    get_session,
)

SYNTHETIC_PASSWORD = "SyntheticAuthentication2026!"


@pytest.fixture
def auth_environment(tmp_path):
    database = tmp_path / "authentication_test.db"

    initialize_database(database)

    user = create_user(
        user_id="auth_student",
        username="authstudent",
        password=SYNTHETIC_PASSWORD,
        role="student",
        database_path=database,
    )

    return database, user


def test_web_a07_01_valid_authentication(auth_environment):
    database, user = auth_environment

    authenticated = authenticate_user(
        username="authstudent",
        password=SYNTHETIC_PASSWORD,
        database_path=database,
    )

    assert authenticated is not None
    assert authenticated.user_id == user.user_id
    assert authenticated.role == "student"

    print("\nWEB-A07-01 - VALID AUTHENTICATION")
    print("Authenticated identity verified: True")
    print("Authenticated role verified: True")
    print("WEB-A07-01: PASS")


def test_web_a07_02_invalid_credentials(auth_environment):
    database, _ = auth_environment

    wrong_password = authenticate_user(
        username="authstudent",
        password="IncorrectSyntheticPassword!",
        database_path=database,
    )

    unknown_user = authenticate_user(
        username="unknownstudent",
        password=SYNTHETIC_PASSWORD,
        database_path=database,
    )

    assert wrong_password is None
    assert unknown_user is None

    print("\nWEB-A07-02 - INVALID CREDENTIALS")
    print("Incorrect password rejected: True")
    print("Unknown username rejected: True")
    print("WEB-A07-02: PASS")


def test_web_a07_04_inactive_account(auth_environment):
    database, user = auth_environment

    session = create_session(
        user,
        database_path=database,
    )

    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            UPDATE users
            SET is_active = 0
            WHERE user_id = ?
            """,
            (user.user_id,),
        )

    authenticated = authenticate_user(
        username="authstudent",
        password=SYNTHETIC_PASSWORD,
        database_path=database,
    )

    existing_session = get_session(
        session.token,
        database_path=database,
    )

    assert authenticated is None
    assert existing_session is None

    print("\nWEB-A07-04 - INACTIVE ACCOUNT")
    print("Inactive account login rejected: True")
    print("Existing session rejected: True")
    print("WEB-A07-04: PASS")


def test_web_a07_05_expired_session(auth_environment):
    database, user = auth_environment

    session = create_session(
        user,
        database_path=database,
    )

    assert get_session(
        session.token,
        database_path=database,
    ) is not None

    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            UPDATE sessions
            SET expires_at = ?
            WHERE token_hash = ?
            """,
            (
                int(time.time()) - 1,
                session.context.token_hash,
            ),
        )

    expired = get_session(
        session.token,
        database_path=database,
    )

    assert expired is None

    print("\nWEB-A07-05 - SESSION EXPIRATION")
    print("Expired session rejected: True")
    print("WEB-A07-05: PASS")


def test_web_a07_06_session_invalidation(auth_environment):
    database, user = auth_environment

    session = create_session(
        user,
        database_path=database,
    )

    assert get_session(
        session.token,
        database_path=database,
    ) is not None

    deleted = delete_session(
        session.token,
        database_path=database,
    )

    assert deleted is True

    assert get_session(
        session.token,
        database_path=database,
    ) is None

    print("\nWEB-A07-06 - SESSION INVALIDATION")
    print("Session deletion successful: True")
    print("Deleted session rejected: True")
    print("WEB-A07-06: PASS")


"""Controlled cryptographic security assessment."""

import hashlib
import sqlite3

from argon2 import extract_parameters
from argon2.low_level import Type

from app.database.connection import initialize_database
from app.database.users import create_user
from app.security.passwords import (
    hash_password,
    verify_password,
)
from app.security.sessions import (
    create_session,
    delete_session,
    get_session,
    hash_session_token,
)

SYNTHETIC_PASSWORD = "SyntheticCryptoTest2026!"


def test_web_a04_02_password_salting():
    first_hash = hash_password(SYNTHETIC_PASSWORD)
    second_hash = hash_password(SYNTHETIC_PASSWORD)

    different_hashes = first_hash != second_hash

    first_valid = verify_password(
        SYNTHETIC_PASSWORD,
        first_hash,
    )

    second_valid = verify_password(
        SYNTHETIC_PASSWORD,
        second_hash,
    )

    wrong_password_rejected = not verify_password(
        "IncorrectSyntheticPassword2026!",
        first_hash,
    )

    parameters = extract_parameters(first_hash)

    print("\nWEB-A04-02 - PASSWORD SALTING")
    print("Algorithm:", parameters.type.name)
    print("Same password produces different hashes:", different_hashes)
    print("First hash verifies:", first_valid)
    print("Second hash verifies:", second_valid)
    print("Incorrect password rejected:", wrong_password_rejected)

    assert parameters.type == Type.ID
    assert parameters.salt_len >= 16
    assert different_hashes
    assert first_valid
    assert second_valid
    assert wrong_password_rejected
    assert SYNTHETIC_PASSWORD not in first_hash
    assert SYNTHETIC_PASSWORD not in second_hash

    print("WEB-A04-02: PASS")


def test_web_a04_03_session_token_storage(tmp_path):
    database = tmp_path / "crypto_security.db"

    initialize_database(database)

    user = create_user(
        user_id="crypto_student_001",
        username="crypto_student",
        password=SYNTHETIC_PASSWORD,
        role="student",
        database_path=database,
    )

    first_session = create_session(
        user,
        database_path=database,
    )

    second_session = create_session(
        user,
        database_path=database,
    )

    expected_hash = hashlib.sha256(
        first_session.token.encode("utf-8")
    ).hexdigest()

    connection = sqlite3.connect(database)

    try:
        stored_tokens = {
            row[0]
            for row in connection.execute(
                "SELECT token_hash FROM sessions"
            ).fetchall()
        }

        stored_password = connection.execute(
            """
            SELECT password_hash
            FROM users
            WHERE user_id = ?
            """,
            (user.user_id,),
        ).fetchone()[0]

    finally:
        connection.close()

    raw_token_absent = (
        first_session.token not in stored_tokens
        and second_session.token not in stored_tokens
    )

    different_tokens = (
        first_session.token != second_session.token
    )

    different_csrf_tokens = (
        first_session.context.csrf_token
        != second_session.context.csrf_token
    )

    print("\nWEB-A04-03 - SESSION TOKEN PROTECTION")
    print("Session token length:", len(first_session.token))
    print("Stored token hash length:", len(expected_hash))
    print("Different session tokens:", different_tokens)
    print("Different CSRF tokens:", different_csrf_tokens)
    print("Raw session tokens absent:", raw_token_absent)
    print("Expected SHA-256 hash stored:", expected_hash in stored_tokens)
    print(
        "Plaintext password absent from password field:",
        stored_password != SYNTHETIC_PASSWORD,
    )

    assert len(first_session.token) >= 43
    assert different_tokens
    assert different_csrf_tokens
    assert raw_token_absent
    assert expected_hash in stored_tokens
    assert len(stored_tokens) == 2

    assert hash_session_token(
        first_session.token
    ) == expected_hash

    assert stored_password != SYNTHETIC_PASSWORD

    assert get_session(
        first_session.token,
        database_path=database,
    ) is not None

    assert delete_session(
        first_session.token,
        database_path=database,
    )

    assert get_session(
        first_session.token,
        database_path=database,
    ) is None

    print("Deleted session cannot be reused: True")
    print("WEB-A04-03: PASS")

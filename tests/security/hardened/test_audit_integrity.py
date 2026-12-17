import sqlite3
from contextlib import closing

import pytest

from app.database.connection import initialize_database
from app.security.audit import record_security_event


@pytest.fixture
def audit_database(tmp_path):
    database = tmp_path / "audit_integrity.db"

    initialize_database(database)

    return database


def create_test_event(database):
    record_security_event(
        event_type="authentication.login",
        outcome="success",
        actor_user_id="synthetic_user",
        resource_type="endpoint",
        resource_id="/api/auth/login",
        database_path=database,
    )


def test_audit_event_cannot_be_modified(audit_database):

    create_test_event(audit_database)

    with closing(sqlite3.connect(audit_database)) as connection:

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                UPDATE security_audit_events
                SET outcome = 'failure'
                WHERE actor_user_id = 'synthetic_user'
                """
            )

        connection.rollback()

        event = connection.execute(
            """
            SELECT outcome
            FROM security_audit_events
            WHERE actor_user_id = 'synthetic_user'
            """
        ).fetchone()

    assert event[0] == "success"

    print("AUDIT_IMMUTABILITY_UPDATE: PASS")


def test_audit_event_cannot_be_deleted(audit_database):

    create_test_event(audit_database)

    with closing(sqlite3.connect(audit_database)) as connection:

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                DELETE FROM security_audit_events
                WHERE actor_user_id = 'synthetic_user'
                """
            )

        connection.rollback()

        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM security_audit_events
            WHERE actor_user_id = 'synthetic_user'
            """
        ).fetchone()[0]

    assert count == 1

    print("AUDIT_IMMUTABILITY_DELETE: PASS")


def test_audit_event_survives_database_reconnection(audit_database):

    create_test_event(audit_database)

    with closing(sqlite3.connect(audit_database)) as connection:

        event = connection.execute(
            """
            SELECT event_type, outcome
            FROM security_audit_events
            WHERE actor_user_id = 'synthetic_user'
            """
        ).fetchone()

    assert event == ("authentication.login", "success")

    print("AUDIT_PERSISTENCE: PASS")


def test_invalid_audit_event_is_rejected(audit_database):

    with pytest.raises(ValueError):

        record_security_event(
            event_type="invalid.event",
            outcome="success",
            database_path=audit_database,
        )

    print("AUDIT_EVENT_VALIDATION: PASS")


def test_invalid_audit_outcome_is_rejected(audit_database):

    with pytest.raises(ValueError):

        record_security_event(
            event_type="authentication.login",
            outcome="invalid",
            database_path=audit_database,
        )

    print("AUDIT_OUTCOME_VALIDATION: PASS")
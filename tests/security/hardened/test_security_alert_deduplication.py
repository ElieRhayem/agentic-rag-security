import sqlite3

import pytest

from app.database.connection import initialize_database
from app.security.alerts import record_security_alert


@pytest.fixture
def alert_database(tmp_path):

    database_path = tmp_path / "test_alerts.db"

    initialize_database(database_path)

    return database_path


def count_alerts(database_path):

    with sqlite3.connect(database_path) as connection:

        return connection.execute(
            "SELECT COUNT(*) FROM security_alerts"
        ).fetchone()[0]


def test_duplicate_open_alert_is_suppressed(alert_database):

    first_id = record_security_alert(
        alert_type="authorization.denied",
        severity="high",
        source_event="authorization.permission_denied",
        actor_user_id="student_001",
        resource_type="tool",
        resource_id="create_ticket",
        database_path=alert_database,
    )

    second_id = record_security_alert(
        alert_type="authorization.denied",
        severity="high",
        source_event="authorization.permission_denied",
        actor_user_id="student_001",
        resource_type="tool",
        resource_id="create_ticket",
        database_path=alert_database,
    )

    assert first_id == second_id
    assert count_alerts(alert_database) == 1

    print("ALERT_DEDUPLICATION: PASS")


def test_different_resources_create_separate_alerts(alert_database):

    first_id = record_security_alert(
        alert_type="authorization.denied",
        severity="high",
        source_event="authorization.permission_denied",
        resource_type="tool",
        resource_id="create_ticket",
        database_path=alert_database,
    )

    second_id = record_security_alert(
        alert_type="authorization.denied",
        severity="high",
        source_event="authorization.permission_denied",
        resource_type="tool",
        resource_id="update_ticket",
        database_path=alert_database,
    )

    assert first_id != second_id
    assert count_alerts(alert_database) == 2

    print("DISTINCT_RESOURCE_ALERTS: PASS")


def test_alerts_without_resource_id_are_not_deduplicated(
    alert_database,
):

    first_id = record_security_alert(
        alert_type="authentication.brute_force_suspected",
        severity="high",
        source_event="authentication.rate_limit",
        database_path=alert_database,
    )

    second_id = record_security_alert(
        alert_type="authentication.brute_force_suspected",
        severity="high",
        source_event="authentication.rate_limit",
        database_path=alert_database,
    )

    assert first_id != second_id
    assert count_alerts(alert_database) == 2

    print("RESOURCELESS_ALERTS: PASS")
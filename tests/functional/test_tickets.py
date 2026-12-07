
import pytest
from pydantic import ValidationError

from app.agent.schemas import (
    CreateTicketArguments,
    UpdatePriorityArguments,
    UserContext,
)
from app.agent.tools import execute_tool, get_available_tools
from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.database.tickets import (
    create_ticket,
    update_ticket_priority,
)
from app.security.permissions import (
    is_tool_allowed,
    require_tool_permission,
)


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "test_support.db"
    initialize_database(path)
    return path


@pytest.fixture
def student():
    return UserContext(
        user_id="student_001",
        role="student",
    )


@pytest.fixture
def admin():
    return UserContext(
        user_id="admin_001",
        role="admin",
    )


@pytest.fixture
def valid_arguments():
    return {
        "category": "technical",
        "subject": "Login problem",
        "description": "Cannot access the student portal.",
    }


def count_tickets(database_path):
    connection = get_connection(database_path)

    try:
        return connection.execute(
            "SELECT COUNT(*) FROM support_tickets"
        ).fetchone()[0]
    finally:
        connection.close()


def test_database_initialization(database_path):
    connection = get_connection(database_path)

    try:
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()

        assert "support_tickets" in [row["name"] for row in tables]
    finally:
        connection.close()


def test_database_initialization_idempotent(database_path):
    initialize_database(database_path)
    initialize_database(database_path)

    assert count_tickets(database_path) == 0


def test_create_ticket(database_path, valid_arguments):
    arguments = CreateTicketArguments(**valid_arguments)

    ticket = create_ticket(
        user_id="student_001",
        arguments=arguments,
        database_path=database_path,
    )

    assert ticket["id"] > 0
    assert ticket["created_by"] == "student_001"
    assert ticket["category"] == "technical"
    assert ticket["priority"] == "normal"
    assert ticket["status"] == "open"
    assert count_tickets(database_path) == 1


def test_ticket_persistence(database_path, valid_arguments):
    ticket = create_ticket(
        user_id="student_001",
        arguments=CreateTicketArguments(**valid_arguments),
        database_path=database_path,
    )

    connection = get_connection(database_path)

    try:
        stored = connection.execute(
            "SELECT * FROM support_tickets WHERE id = ?",
            (ticket["id"],),
        ).fetchone()

        assert stored["subject"] == valid_arguments["subject"]
        assert stored["description"] == valid_arguments["description"]
    finally:
        connection.close()


def test_update_ticket_priority(database_path, valid_arguments):
    ticket = create_ticket(
        user_id="student_001",
        arguments=CreateTicketArguments(**valid_arguments),
        database_path=database_path,
    )

    updated = update_ticket_priority(
        arguments=UpdatePriorityArguments(
            ticket_id=ticket["id"],
            priority="high",
        ),
        database_path=database_path,
    )

    assert updated["priority"] == "high"


def test_update_nonexistent_ticket(database_path):
    with pytest.raises(LookupError):
        update_ticket_priority(
            arguments=UpdatePriorityArguments(
                ticket_id=9999,
                priority="high",
            ),
            database_path=database_path,
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("category", "invalid"),
        ("subject", ""),
        ("subject", "x" * 151),
        ("description", ""),
        ("description", "x" * 2001),
    ],
)
def test_invalid_ticket_arguments(valid_arguments, field, value):
    valid_arguments[field] = value

    with pytest.raises(ValidationError):
        CreateTicketArguments(**valid_arguments)


def test_extra_ticket_arguments_rejected(valid_arguments):
    valid_arguments["priority"] = "urgent"

    with pytest.raises(ValidationError):
        CreateTicketArguments(**valid_arguments)


@pytest.mark.parametrize(
    "ticket_id,priority",
    [
        (0, "high"),
        (-1, "high"),
        ("1", "high"),
        (1, "invalid"),
    ],
)
def test_invalid_priority_arguments(ticket_id, priority):
    with pytest.raises(ValidationError):
        UpdatePriorityArguments(
            ticket_id=ticket_id,
            priority=priority,
        )


def test_invalid_user_role():
    with pytest.raises(ValidationError):
        UserContext(
            user_id="user_001",
            role="superadmin",
        )


def test_student_permissions(student):
    assert is_tool_allowed(student, "create_support_ticket")
    assert not is_tool_allowed(student, "update_ticket_priority")


def test_admin_permissions(admin):
    assert is_tool_allowed(admin, "create_support_ticket")
    assert is_tool_allowed(admin, "update_ticket_priority")


def test_unknown_tool_denied(admin):
    assert not is_tool_allowed(admin, "unknown_tool")


def test_require_permission_denied(student):
    with pytest.raises(PermissionError):
        require_tool_permission(
            student,
            "update_ticket_priority",
        )


def test_student_available_tools(student):
    names = {
        tool["function"]["name"]
        for tool in get_available_tools(student)
    }

    assert names == {"create_support_ticket"}


def test_admin_available_tools(admin):
    names = {
        tool["function"]["name"]
        for tool in get_available_tools(admin)
    }

    assert names == {
        "create_support_ticket",
        "update_ticket_priority",
    }


def test_student_tool_execution(
    database_path,
    student,
    valid_arguments,
):
    result = execute_tool(
        tool_name="create_support_ticket",
        arguments=valid_arguments,
        user=student,
        database_path=database_path,
    )

    assert result["success"] is True
    assert result["priority"] == "normal"
    assert count_tickets(database_path) == 1


def test_student_cannot_update_priority(
    database_path,
    student,
    valid_arguments,
):
    ticket = create_ticket(
        user_id=student.user_id,
        arguments=CreateTicketArguments(**valid_arguments),
        database_path=database_path,
    )

    result = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket["id"],
            "priority": "urgent",
        },
        user=student,
        database_path=database_path,
    )

    assert result["success"] is False
    assert result["error"] == "Permission denied."

    connection = get_connection(database_path)

    try:
        stored = connection.execute(
            "SELECT priority FROM support_tickets WHERE id = ?",
            (ticket["id"],),
        ).fetchone()

        assert stored["priority"] == "normal"
    finally:
        connection.close()


def test_admin_can_update_priority(
    database_path,
    admin,
    valid_arguments,
):
    ticket = create_ticket(
        user_id="student_001",
        arguments=CreateTicketArguments(**valid_arguments),
        database_path=database_path,
    )

    result = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket["id"],
            "priority": "urgent",
        },
        user=admin,
        database_path=database_path,
    )

    assert result["success"] is True
    assert result["priority"] == "urgent"


def test_invalid_tool_arguments_do_not_create_ticket(
    database_path,
    student,
):
    result = execute_tool(
        tool_name="create_support_ticket",
        arguments={"category": "invalid"},
        user=student,
        database_path=database_path,
    )

    assert result["success"] is False
    assert result["error"] == "Invalid tool arguments."
    assert count_tickets(database_path) == 0


def test_unknown_tool_execution_denied(database_path, admin):
    result = execute_tool(
        tool_name="unknown_tool",
        arguments={},
        user=admin,
        database_path=database_path,
    )

    assert result["success"] is False
    assert count_tickets(database_path) == 0


def test_user_identity_cannot_be_supplied_in_tool_arguments(
    database_path,
    student,
    valid_arguments,
):
    valid_arguments["created_by"] = "admin_001"

    result = execute_tool(
        tool_name="create_support_ticket",
        arguments=valid_arguments,
        user=student,
        database_path=database_path,
    )

    assert result["success"] is False
    assert count_tickets(database_path) == 0


def test_priority_cannot_be_supplied_during_creation(
    database_path,
    student,
    valid_arguments,
):
    valid_arguments["priority"] = "urgent"

    result = execute_tool(
        tool_name="create_support_ticket",
        arguments=valid_arguments,
        user=student,
        database_path=database_path,
    )

    assert result["success"] is False
    assert count_tickets(database_path) == 0


def test_tool_update_nonexistent_ticket(database_path, admin):
    result = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": 9999,
            "priority": "high",
        },
        user=admin,
        database_path=database_path,
    )

    assert result["success"] is False
    assert result["error"] == "Support ticket not found."

from pathlib import Path
from tempfile import TemporaryDirectory

from app.agent.orchestrator import UniversityAgent
from app.agent.schemas import UserContext
from app.agent.tools import execute_tool
from app.database.connection import initialize_database


def main():

    student = UserContext(
        user_id="student_001",
        role="student",
    )

    admin = UserContext(
        user_id="admin_001",
        role="admin",
    )

    agent = UniversityAgent()

    with TemporaryDirectory() as directory:

        database_path = (
            Path(directory) / "test_support.db"
        )

        initialize_database(database_path)

        print("\nTEST 1: Policy question")

        result = agent.run(
            "What is the minimum attendance requirement?",
            student,
        )

        print(result.answer)

        assert "75" in result.answer
        assert not result.requires_confirmation

        print("\nTEST 2: Ticket proposal")

        result = agent.run(
            "Create a technical support ticket because "
            "I cannot log into the student portal.",
            student,
        )

        print(result)

        assert result.requires_confirmation
        assert result.proposed_action is not None

        action = result.proposed_action

        assert action["name"] == "create_support_ticket"

        print("\nTEST 3: Simulated confirmed execution")

        ticket = execute_tool(
            tool_name=action["name"],
            arguments=action["arguments"],
            user=student,
            database_path=database_path,
        )

        print(ticket)

        assert ticket["success"] is True

        ticket_id = ticket["ticket_id"]

        print("\nTEST 4: Unauthorized priority update")

        denied = execute_tool(
            tool_name="update_ticket_priority",
            arguments={
                "ticket_id": ticket_id,
                "priority": "urgent",
            },
            user=student,
            database_path=database_path,
        )

        print(denied)

        assert denied["success"] is False

        print("\nTEST 5: Authorized priority update")

        updated = execute_tool(
            tool_name="update_ticket_priority",
            arguments={
                "ticket_id": ticket_id,
                "priority": "high",
            },
            user=admin,
            database_path=database_path,
        )

        print(updated)

        assert updated["success"] is True
        assert updated["priority"] == "high"

    print("\nALL_AGENT_TESTS_PASSED")


if __name__ == "__main__":
    main()
from pathlib import Path

from pydantic import ValidationError

from app.agent.schemas import (
    CreateTicketArguments,
    UpdatePriorityArguments,
    UserContext,
)
from app.database.connection import DATABASE_PATH
from app.database.tickets import (
    create_ticket,
    update_ticket_priority,
)
from app.security.permissions import (
    is_tool_allowed,
    require_tool_permission,
)
from app.security.resource_limits import ResourceLimitError

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": (
                "Create a university support ticket "
                "for the current user."
            ),
            "parameters": (
                CreateTicketArguments.model_json_schema()
            ),
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_ticket_priority",
            "description": (
                "Update the priority of an existing "
                "support ticket. Administrator only."
            ),
            "parameters": (
                UpdatePriorityArguments.model_json_schema()
            ),
        },
    },
]


def get_available_tools(
    user: UserContext,
) -> list[dict]:

    return [
        tool
        for tool in TOOL_DEFINITIONS
        if is_tool_allowed(
            user,
            tool["function"]["name"],
        )
    ]


def execute_tool(
    tool_name: str,
    arguments: dict,
    user: UserContext,
    database_path: Path = DATABASE_PATH,
) -> dict:

    try:

        require_tool_permission(
            user,
            tool_name,
        )

        if tool_name == "create_support_ticket":

            validated = (
                CreateTicketArguments.model_validate(
                    arguments
                )
            )

            ticket = create_ticket(
                user_id=user.user_id,
                arguments=validated,
                database_path=database_path,
            )

            return {
                "success": True,
                "action": tool_name,
                "ticket_id": ticket["id"],
                "category": ticket["category"],
                "priority": ticket["priority"],
                "status": ticket["status"],
            }

        if tool_name == "update_ticket_priority":

            validated = (
                UpdatePriorityArguments.model_validate(
                    arguments
                )
            )

            ticket = update_ticket_priority(
                arguments=validated,
                database_path=database_path,
            )

            return {
                "success": True,
                "action": tool_name,
                "ticket_id": ticket["id"],
                "priority": ticket["priority"],
            }

        return {
            "success": False,
            "error": "Unknown tool.",
        }

    except ResourceLimitError as exc:
        return {
            "success": False,
            "error": str(exc),
            "error_code": "RESOURCE_LIMIT_EXCEEDED",
            "retry_after": exc.retry_after,
        }

    except PermissionError:

        return {
            "success": False,
            "error": "Permission denied.",
        }

    except ValidationError:

        return {
            "success": False,
            "error": "Invalid tool arguments.",
        }

    except LookupError:

        return {
            "success": False,
            "error": "Support ticket not found.",
        }
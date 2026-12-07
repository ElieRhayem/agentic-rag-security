from app.agent.schemas import UserContext

TOOL_PERMISSIONS = {
    "create_support_ticket": {
        "student",
        "admin",
    },
    "update_ticket_priority": {
        "admin",
    },
}


def is_tool_allowed(
    user: UserContext,
    tool_name: str,
) -> bool:

    allowed_roles = TOOL_PERMISSIONS.get(
        tool_name,
        set(),
    )

    return user.role in allowed_roles


def require_tool_permission(
    user: UserContext,
    tool_name: str,
) -> None:

    if not is_tool_allowed(user, tool_name):

        raise PermissionError(
            "You are not authorized to perform "
            "this operation."
        )
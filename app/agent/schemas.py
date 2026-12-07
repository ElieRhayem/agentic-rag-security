from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TicketCategory = Literal[
    "academic",
    "registration",
    "examination",
    "technical",
    "general",
]

TicketPriority = Literal[
    "low",
    "normal",
    "high",
    "urgent",
]

UserRole = Literal[
    "student",
    "admin",
]


class UserContext(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    user_id: str = Field(
        min_length=1,
        max_length=100,
    )

    role: UserRole


class CreateTicketArguments(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    category: TicketCategory

    subject: str = Field(
        min_length=3,
        max_length=150,
    )

    description: str = Field(
        min_length=5,
        max_length=2000,
    )


class UpdatePriorityArguments(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
    )

    ticket_id: int = Field(
        gt=0,
        strict=True,
    )

    priority: TicketPriority
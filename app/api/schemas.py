from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
    )

    username: str = Field(
        min_length=3,
        max_length=50,
    )

    password: str = Field(
        min_length=1,
        max_length=128,
    )

class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    question: str = Field(
        min_length=1,
        max_length=2000,
    )


class ActionDecisionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
    )
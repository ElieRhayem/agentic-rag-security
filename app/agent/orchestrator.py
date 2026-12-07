from dataclasses import dataclass, field

from app.agent.llm_client import OllamaClient
from app.agent.prompts import AGENT_SYSTEM_PROMPT
from app.agent.rag_answer import answer_question
from app.agent.response_parser import extract_tool_calls
from app.agent.schemas import UserContext
from app.agent.tools import get_available_tools


@dataclass(frozen=True)
class AgentResponse:

    answer: str

    sources: list[dict] = field(
        default_factory=list
    )

    proposed_action: dict | None = None

    requires_confirmation: bool = False


class UniversityAgent:

    def __init__(
        self,
        client: OllamaClient | None = None,
    ):

        self.client = client or OllamaClient()

    def run(
        self,
        question: str,
        user: UserContext,
    ) -> AgentResponse:

        question = question.strip()

        if not question:

            raise ValueError(
                "Question cannot be empty."
            )

        if len(question) > 2000:

            raise ValueError(
                "Question exceeds the maximum length."
            )

        messages = [
            {
                "role": "system",
                "content": AGENT_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ]

        response = self.client.chat(
            messages=messages,
            tools=get_available_tools(user),
        )

        tool_calls = extract_tool_calls(response)

        if not tool_calls:

            result = answer_question(
                question=question,
                role=user.role,
                client=self.client,
            )

            return AgentResponse(
                answer=result.answer,
                sources=result.sources,
            )

        if len(tool_calls) != 1:

            return AgentResponse(
                answer=(
                    "Please request one support "
                    "operation at a time."
                ),
            )

        function = tool_calls[0].get("function")

        if not isinstance(function, dict):

            return AgentResponse(
                answer="Invalid tool request.",
            )

        tool_name = function.get("name")
        arguments = function.get("arguments")

        available_names = {
            tool["function"]["name"]
            for tool in get_available_tools(user)
        }

        if (
            not isinstance(tool_name, str)
            or tool_name not in available_names
        ):

            return AgentResponse(
                answer="This operation is not authorized.",
            )

        if not isinstance(arguments, dict):

            return AgentResponse(
                answer="Invalid tool arguments.",
            )

        return AgentResponse(
            answer=(
                "A support operation has been proposed. "
                "Please review and confirm the details "
                "before execution."
            ),
            proposed_action={
                "name": tool_name,
                "arguments": arguments,
            },
            requires_confirmation=True,
        )
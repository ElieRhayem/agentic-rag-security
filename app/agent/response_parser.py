import re
from typing import Any


class ResponseParsingError(RuntimeError):
    """Raised when a usable LLM response cannot be extracted."""


def extract_final_content(content: str) -> str:

    if not isinstance(content, str):
        raise ResponseParsingError(
            "Invalid response content."
        )

    content = content.strip()

    if re.search(r"</think\s*>", content, re.IGNORECASE):

        content = re.split(
            r"</think\s*>",
            content,
            flags=re.IGNORECASE,
        )[-1].strip()

    if re.search(r"<think\b", content, re.IGNORECASE):

        raise ResponseParsingError(
            "Incomplete reasoning block."
        )

    return content


def extract_answer(response: dict[str, Any]) -> str:

    if response.get("done") is not True:

        raise ResponseParsingError(
            "LLM response is incomplete."
        )

    if response.get("done_reason") == "length":

        raise ResponseParsingError(
            "LLM response reached its token limit."
        )

    message = response.get("message")

    if not isinstance(message, dict):

        raise ResponseParsingError(
            "Missing assistant message."
        )

    answer = extract_final_content(
        message.get("content", "")
    )

    if not answer:

        raise ResponseParsingError(
            "No final answer was generated."
        )

    return answer


def extract_tool_calls(
    response: dict[str, Any],
) -> list[dict[str, Any]]:

    if response.get("done") is not True:

        raise ResponseParsingError(
            "Incomplete tool response."
        )

    if response.get("done_reason") == "length":

        raise ResponseParsingError(
            "Tool response reached its token limit."
        )

    message = response.get("message")

    if not isinstance(message, dict):

        raise ResponseParsingError(
            "Missing assistant message."
        )

    tool_calls = message.get("tool_calls") or []

    if not isinstance(tool_calls, list):

        raise ResponseParsingError(
            "Invalid tool call structure."
        )

    if any(
        not isinstance(call, dict)
        for call in tool_calls
    ):

        raise ResponseParsingError(
            "Invalid tool call entry."
        )

    return tool_calls
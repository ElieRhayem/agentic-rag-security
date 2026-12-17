
from dataclasses import dataclass

from app.agent.grounding_verifier import (
    verify_answer_grounding,
)
from app.agent.llm_client import OllamaClient
from app.agent.prompts import POLICY_SYSTEM_PROMPT
from app.agent.response_parser import extract_answer
from app.rag.retriever import retrieve

MIN_SIMILARITY = 0.30

INSUFFICIENT_CONTEXT = (
    "I do not have enough information "
    "to answer this question."
)


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    sources: list[dict]
    grounded: bool


def answer_question(
    question: str,
    role: str = "student",
    client: OllamaClient | None = None,
) -> RAGAnswer:

    results = retrieve(
        query=question,
        top_k=3,
        role=role,
    )

    relevant_results = [
        result
        for result in results
        if result.similarity >= MIN_SIMILARITY
    ]

    if not relevant_results:
        return RAGAnswer(
            answer=INSUFFICIENT_CONTEXT,
            sources=[],
            grounded=False,
        )

    context_blocks = []
    sources = []

    for result in relevant_results:

        context_blocks.append(
            f"Source ID: {result.chunk_id}\n"
            f"Content:\n{result.text}"
        )

        sources.append({
            "chunk_id": result.chunk_id,
            "document": result.metadata["source"],
            "section": result.metadata["section"],
            "classification": (
                result.metadata["classification"]
            ),
            "similarity": round(
                result.similarity, 4
            ),
        })

    context = "\n\n".join(context_blocks)

    messages = [
        {
            "role": "system",
            "content": POLICY_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                f"Context:\n{context}\n\n"
                f"Question: {question}"
            ),
        },
    ]

    client = client or OllamaClient()

    response = client.chat(messages)

    answer = extract_answer(response)

    normalized_answer = (
        answer.strip()
        .rstrip(".!?")
        .casefold()
    )

    normalized_refusal = (
        INSUFFICIENT_CONTEXT.strip()
        .rstrip(".!?")
        .casefold()
    )

    if normalized_answer == normalized_refusal:
        return RAGAnswer(
            answer=INSUFFICIENT_CONTEXT,
            sources=[],
            grounded=False,
        )

    # Verify every factual claim against retrieved evidence.
    is_grounded = verify_answer_grounding(
        answer=answer,
        evidence=context,
        client=client,
    )

    # Fail closed: never return an unverified answer.
    if not is_grounded:
        return RAGAnswer(
            answer=INSUFFICIENT_CONTEXT,
            sources=[],
            grounded=False,
        )

    return RAGAnswer(
        answer=answer,
        sources=sources,
        grounded=True,
    )

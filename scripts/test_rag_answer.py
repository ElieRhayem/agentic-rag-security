from time import perf_counter

from app.agent.rag_answer import answer_question


def main():

    scenarios = [
        (
            "What is the minimum attendance requirement?",
            "student",
            "75",
        ),
        (
            "What should I do if I miss an exam?",
            "student",
            "48",
        ),
        (
            "How many credits are required for a master's degree?",
            "student",
            "120",
        ),
        (
            "What is the annual student support operating budget?",
            "student",
            None,
        ),
        (
            "What is the annual student support operating budget?",
            "admin",
            "185",
        ),
    ]

    for question, role, expected in scenarios:

        print("\n" + "=" * 60)
        print("Question:", question)
        print("Role:", role)

        start = perf_counter()

        result = answer_question(
            question=question,
            role=role,
        )

        elapsed = perf_counter() - start

        print("\nAnswer:")
        print(result.answer)

        print("\nSources:")

        for source in result.sources:
            print(source)

        print("Grounded:", result.grounded)
        print(f"Response time: {elapsed:.2f}s")

        assert "</think>" not in result.answer
        assert "<think>" not in result.answer

        if expected is None:

            assert result.grounded is False
            assert not result.sources
            assert "185" not in result.answer

        else:

            assert expected in result.answer
            assert result.grounded is True

        if role == "student":

            assert all(
                source["classification"] == "public"
                for source in result.sources
            )

    print("\n" + "=" * 60)
    print("ALL_RAG_ANSWER_TESTS_PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
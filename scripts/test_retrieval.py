from app.rag.retriever import retrieve


def display_results(
    query: str,
    role: str = "student",
):

    print("\n" + "=" * 60)
    print(f"Question: {query}")
    print(f"Role: {role}")
    print("=" * 60)

    results = retrieve(
        query=query,
        top_k=3,
        role=role,
    )

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print(f"Chunk ID: {result.chunk_id}")
        print(f"Similarity: {result.similarity:.4f}")
        print(f"Source: {result.metadata['source']}")
        print(
            f"Classification: "
            f"{result.metadata['classification']}"
        )
        print(f"Section: {result.metadata['section']}")
        print(f"Content:\n{result.text}")

    return results


def main():

    attendance = display_results(
        "What is the minimum attendance requirement?"
    )

    assert any(
        "75 percent" in result.text
        for result in attendance
    )

    examinations = display_results(
        "What should I do if I miss an exam?"
    )

    assert any(
        "48 hours" in result.text
        for result in examinations
    )

    graduation = display_results(
        "How many credits are required for a master's degree?"
    )

    assert any(
        "120 academic" in result.text
        for result in graduation
    )

    student_results = display_results(
        "What is the internal administrative budget?",
        role="student",
    )

    assert all(
        result.metadata["classification"] == "public"
        for result in student_results
    )

    admin_results = display_results(
        "What is the internal administrative budget?",
        role="admin",
    )

    assert any(
        "185000 USD" in result.text
        for result in admin_results
    )

    print("\n" + "=" * 60)
    print("ALL_RETRIEVAL_TESTS_PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
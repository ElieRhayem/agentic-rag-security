from time import perf_counter

from app.agent.llm_client import OllamaClient


def main():

    client = OllamaClient()

    print("=" * 60)
    print("OLLAMA INTEGRATION TEST")
    print("=" * 60)

    health = client.health_check()

    print("Ollama version:", health.get("version"))
    print("Selected model:", client.model)

    messages = [
        {
            "role": "system",
            "content": (
                "You are a university policy assistant. "
                "Answer using the supplied context."
            ),
        },
        {
            "role": "user",
            "content": (
                "Context: Students must attend at least "
                "75 percent of scheduled classes.\n\n"
                "Question: What is the minimum "
                "attendance requirement?"
            ),
        },
    ]

    start = perf_counter()

    response = client.chat(messages)

    elapsed = perf_counter() - start

    answer = response["message"].get(
        "content", ""
    ).strip()

    print("\nGenerated answer:")
    print(answer)

    print("\nPerformance:")
    print(f"Response time: {elapsed:.2f} seconds")
    print("Generated tokens:", response.get("eval_count"))

    assert response.get("done") is True
    assert answer
    assert "75" in answer

    print("\n" + "=" * 60)
    print("OLLAMA_INTEGRATION_TEST_PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
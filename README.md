# Agentic RAG Security Assessment

## Project Title

Security Assessment and Hardening of an Agentic RAG-Based University Policy Assistant

## Academic Context

- Degree: Master's in Artificial Intelligence
- Course: AI in Cybersecurity
- Project Type: Type 2 - RAG or DAG Embedding Testing

## Objective

Develop a lightweight agentic Retrieval-Augmented Generation
application and evaluate its security using the OWASP Web Top 10
and OWASP Top 10 for LLM Applications.

The project includes vulnerability identification, risk assessment,
security mitigation, and before-and-after validation.

## Testing Scope

All security testing is restricted to the locally developed
application and explicitly authorized testing environments.

Only synthetic university documents and fictional user data
are used.

## Technology Stack

- Python 3.11
- FastAPI
- ChromaDB (planned)
- Sentence Transformers (planned)
- SQLite
- Kali Linux
- OWASP ZAP
- Pytest
- Git

## Project Status

Under development.

## Security Assessment Methodology

1. Establish a functional application baseline.
2. Define the authorized testing scope.
3. Evaluate OWASP Web and LLM security categories.
4. Document observed weaknesses and supporting evidence.
5. Apply approved security mitigations.
6. Retest and compare results.
7. Document residual risks and conclusions.

## Phase 3 — Local LLM Integration and Agentic Functionality

The University Policy Assistant integrates a locally hosted Qwen3:4B language model through Ollama. The application communicates with Ollama using its REST API, eliminating the dependency on external paid LLM APIs.

### LLM Configuration

| Parameter                | Value                  |
| ------------------------ | ---------------------- |
| Provider                 | Ollama                 |
| Model                    | qwen3:4b               |
| API endpoint             | http://127.0.0.1:11434 |
| Temperature              | 0.0                    |
| Context window           | 4096 tokens            |
| Maximum generated tokens | 512                    |
| Request timeout          | 180 seconds            |
| Model keep-alive         | 10 minutes             |

### Agentic Capabilities

The system supports:

- University policy question answering using retrieved document context.
- Source identification and citation.
- Role-based retrieval of public and restricted documents.
- Support ticket creation for students and administrators.
- Support ticket priority modification for administrators.
- Human confirmation proposals before support operations.
- Backend tool authorization and argument validation.

Support tickets are stored in a local SQLite database. All university policies, user identities and administrative information are synthetic and intended exclusively for academic testing.

### Preliminary Security Controls

The current implementation includes:

- Role-based document retrieval.
- Role-based tool authorization.
- Tool allowlisting.
- Pydantic argument validation.
- Parameterized SQLite queries.
- User input length restrictions.
- Rejection of incomplete LLM responses.
- Filtering of observed LLM reasoning markers.
- Abstention when sufficiently relevant document context is unavailable.
- Separation of action proposals from tool execution.

These controls constitute the initial implementation and will be evaluated during the formal OWASP Web and LLM security assessments.

Authentication, session management and server-side confirmation enforcement will be implemented in the web application phase.

### Running the Application Components

Start Ollama and download the required model:

```powershell
ollama pull qwen3:4b
```

Initialize the vector store and SQLite database:

```powershell
python -m scripts.ingest_documents
python -m scripts.initialize_database
```

Run the integration tests:

```powershell
python -m scripts.test_ollama
python -m scripts.test_rag_answer
python -m scripts.test_agent
```

Run the automated functional test suite:

```powershell
python -m pytest tests/functional -v
```

Verify code quality and dependency consistency:

```powershell
python -m ruff check app scripts tests
python -m pip check
```

Functional validation evidence is available in `evidence/functional/`.

The automated tests include mocked LLM responses and temporary SQLite databases to provide repeatable validation without modifying the application database.

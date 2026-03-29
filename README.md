# DocuAnalyzer API

DocuAnalyzer API is a backend system focused on Natural Language Processing (NLP) designed under the principles of **Clean Architecture**, **SOLID**, and **Clean Code**. The system receives plain text requests, enqueues asynchronous analysis tasks via Celery, classifies documents and extracts simulated entities, and stores the results in PostgreSQL for future querying.

---

## Architecture Diagram

The project strictly follows a concentric layer structure, where dependencies always point inward (towards the domain core).

```mermaid
graph TD
    subgraph "External Interfaces (Frameworks & Drivers)"
        FastAPI("FastAPI<br/>(REST API)")
        CeleryWorker("Celery Worker<br/>(Async Tasks)")
        PostgreSQL[("PostgreSQL<br/>(Database)")]
        Redis[("Redis<br/>(Message Broker)")]
    end

    subgraph "Interface Adapters"
        Controllers("API Routers & Schemas")
        DI_Container("Dependency Injection")
        SQLRepo("SqlAlchemy Repository")
        MockAI("MockAIService")
        CeleryQueue("CeleryTaskQueue")
    end

    subgraph "Use Cases (Application Logic)"
        SubmitUC("SubmitDocumentUseCase")
        GetUC("GetDocumentUseCase")
        ProcessUC("ProcessDocumentUseCase")
    end

    subgraph "Domain Elements (Enterprise Logic)"
        Entity_Doc("Document (Entity)")
        Entity_AR("AnalysisResult (Value Object)")
        Interfaces("Ports (Interfaces)")
        Exceptions("DomainExceptions")
    end

    %% API Layer pointing inward
    FastAPI --> Controllers
    Controllers --> DI_Container
    DI_Container --> SubmitUC
    DI_Container --> GetUC

    %% Worker pointing inward
    CeleryWorker --> ProcessUC
    CeleryWorker --> Redis

    %% Adapters pointing inward
    SQLRepo -. "Implements" .-> Interfaces
    MockAI -. "Implements" .-> Interfaces
    CeleryQueue -. "Implements" .-> Interfaces

    %% Infrastructure pointing to adapters
    SQLRepo --> PostgreSQL
    CeleryQueue --> Redis

    %% Use Cases pointing to Domain
    SubmitUC --> Interfaces
    SubmitUC --> Entity_Doc
    GetUC --> Interfaces
    ProcessUC --> Interfaces
    ProcessUC --> Entity_AR
    ProcessUC --> Exceptions
```

---

## Local Deployment (Docker Compose)

The easiest way to deploy the entire ecosystem (API, Database, Message Broker, and Worker) locally is using Docker.

1. Ensure you have **Docker** and **Docker Compose** installed on your system.
2. Clone the repository and navigate to the root directory.
3. The `docker-compose.yml` file automatically exposes the FastAPI application on port `8000` and manages the dependencies between microservices.
4. To avoid running Alembic migrations manually at this stage, it is recommended to spin up the containers via the following command:

```bash
docker-compose up --build -d
```

> **Note:** The first time may take a while as it downloads the `postgres:16-alpine` and `redis:7-alpine` images, builds the `python:3.11-slim` container, and installs all dependencies.

To check the logs in real-time (for example, to watch the Celery workers finish an asynchronous task):
```bash
docker-compose logs -f worker
```

---

## Example Interactions using cURL

Once the container is started, the API will be exposed at `http://localhost:8000`. You can also explore the Swagger interface and run tests directly by navigating to `http://localhost:8000/docs`.

### 1. Submit a Document for Analysis

This will immediately create the entity with a `pending` status in the database and enqueue the analysis (an AI simulation that will take ~2 seconds).

**Request:**
```bash
curl -X POST "http://localhost:8000/documents/" \
     -H "Content-Type: application/json" \
     -d '{
           "content": "This is a short urgent text, please confirm with John immediately for corporate review."
         }'
```

**Expected Response** (HTTP 202 Accepted):
```json
{
  "id": "e6a17bfe-1234-4abcd-1234-abcdef123456",
  "status": "pending",
  "content": "This is a short urgent text, please confirm with John immediately for corporate review.",
  "analysis_result": null,
  "created_at": "2026-03-24T18:00:00.000000",
  "updated_at": "2026-03-24T18:00:00.000000"
}
```

### 2. Get Document Status

Using the `"id"` returned from the previous block, perform a GET request to the API to see the results returned by the virtual intelligence layer and asynchronous worker.

**Request:** *(Replace `{id}` with your actual generated UUID)*
```bash
curl -X GET "http://localhost:8000/documents/e6a17bfe-1234-4abcd-1234-abcdef123456"
```

**Expected Response** (HTTP 200 OK — assuming you queried after a couple of seconds):
```json
{
  "id": "e6a17bfe-1234-4abcd-1234-abcdef123456",
  "status": "completed",
  "content": "This is a short urgent text, please confirm with John immediately for corporate review.",
  "analysis_result": {
    "classification": "short_text",
    "confidence": 0.89,
    "entities": [
      {
        "type": "priority",
        "value": "high"
      },
      {
        "type": "person",
        "value": "John"
      }
    ],
    "language": "en",
    "summary": "Mock summary of content with length 96."
  },
  "created_at": "2026-03-24T18:00:00.000000",
  "updated_at": "2026-03-24T18:00:02.132000"
}
```

---

## Unit and Integration Tests using Pytest

The project has comprehensive code coverage (+80%). The Domain and Use Case layers are 100% isolated using fake dependency injection (native async mocks). The Repository layer is verified using a fast in-memory database employing `aiosqlite`.

### Test Environment Setup

If you are using your own virtual environment (outside of Docker):
```bash
# 1. Create and activate your virtual environment
python -m venv venv
.\venv\Scripts\activate   # (Windows)
source venv/bin/activate  # (Linux / MacOS)

# 2. Install dependencies alongside testing tools (already present in requirements.txt)
pip install -r requirements.txt
```

### Run the entire test suite

To run the main suite and collect coverage reports:

```bash
pytest --cov=src
```

### Run Specific Tests

To run only unit tests fully isolating mock dependencies:
```bash
pytest tests/unit/ -v
```

To guarantee that the Adapters with ORM/SQLAlchemy save states and properly hydrate result mappings using the local in-memory DB:
```bash
pytest tests/integration/ -v
```

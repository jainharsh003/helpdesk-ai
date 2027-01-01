# Helpdesk AI – Gemini-Powered IT Support Assistant

## Project Description

Helpdesk AI is a Python-based project that demonstrates the development of an AI-powered IT support assistant and a REST API for managing helpdesk support tickets.

The project uses Google's Gemini API to answer IT helpdesk-related queries. It also provides a FastAPI-based ticket management system backed by PostgreSQL for persistent storage.

The project covers LLM integration, prompt engineering, REST API development, database integration, input validation, error handling, structured LLM output, document ingestion, vector embeddings, Retrieval-Augmented Generation (RAG), agent workflows, conditional routing, and automated testing.

## Tech Stack

- **Language:** Python
- **LLM:** Google Gemini
- **LLM Framework:** LangChain
- **Agent Workflow Framework:** LangGraph
- **API Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Data Validation:** Pydantic
- **Environment Management:** python-dotenv
- **Testing:** Pytest, HTTPX
- **Database Driver:** psycopg2-binary
- **Vector Database:** ChromaDB
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Document Splitting:** LangChain Text Splitters
- **Graph Visualization:** Grandalf

## Project Structure

```text
helpdesk-ai/
│
├── app/
│   ├── __init__.py
│   ├── classifier.py
│   ├── database.py
│   ├── graph.py
│   ├── models.py
│   ├── main.py
│   └── qa.py
│
├── docs/
│   ├── classify_results.md
│   ├── retrieval_results.md
│   ├── ask_results.md
│   ├── graph_workflow.md
│   ├── graph_results.md
│   │
│   └── knowledge/
│       ├── expense_policy.md
│       ├── faq.md
│       ├── it_help_guide.md
│       ├── leave_policy.md
│       └── onboarding_guide.md
│
├── prompts/
│   ├── classify.txt
│   └── ask.txt
│
├── tests/
│   ├── __init__.py
│   ├── test_tickets.py
│   ├── test_ingest.py
│   ├── test_ask.py
│   └── test_graph.py
│
├── .env                  # Environment variables (not committed)
├── .gitignore
├── ingest.py             # RAG document ingestion pipeline
├── llm_hello.py
├── requirements.txt
└── README.md

# Generated locally and excluded from Git:
# chroma_db/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/jainharsh003/helpdesk-ai.git
cd helpdesk-ai
```

### 2. Create a Virtual Environment

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
```

**macOS / Linux:**

```bash
python3.12 -m venv .venv
```

Python 3.12 is recommended for compatibility with the project dependencies.

### 3. Activate the Virtual Environment

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## PostgreSQL Database Setup

1. Install PostgreSQL if it is not already installed.
2. Start the PostgreSQL service.
3. Create two databases:
   - `helpdesk_db` – application database.
   - `helpdesk_test` – automated testing database.
4. Configure the database connection strings in your `.env` file.

The databases must exist before running the application. The application automatically creates the required `tickets` table when FastAPI starts.

## Environment Configuration

Create a `.env` file in the project root directory.

Add the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql://postgres:your_password@localhost:5432/helpdesk_db

TEST_DATABASE_URL=postgresql://postgres:your_password@localhost:5432/helpdesk_test
```

Replace the placeholder values with your own Gemini API key and PostgreSQL credentials.

### Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key used to authenticate with Gemini |
| `DATABASE_URL` | PostgreSQL connection string for the application |
| `TEST_DATABASE_URL` | Separate PostgreSQL database used for automated tests |

**Important:** Never commit your `.env` file or expose database credentials and API keys.

---

# Development Progress

## Day 1: Gemini-Powered Helpdesk Assistant

Implemented a command-line application using Google's Gemini API.

### Features

- Integration with Google's Gemini API.
- System prompt-based AI assistant behaviour.
- User-defined questions through command-line arguments.
- Configurable temperature parameter.
- API key management using environment variables.
- Retry mechanism for temporary API failures.
- Basic exception handling.

### Run the Application

```bash
python llm_hello.py "How can I reset my company password?" --temperature 0
```

The default temperature is `0.0`.

## Day 2: REST API with FastAPI

Implemented a REST API for managing helpdesk support tickets using FastAPI.

Initially, tickets were stored in an in-memory Python list.

### API Endpoints

| Method | Endpoint | Description | Status Code |
|---|---|---|---|
| POST | `/tickets` | Create a ticket | 201 |
| GET | `/tickets` | Retrieve all tickets | 200 |
| GET | `/tickets/{ticket_id}` | Retrieve a ticket by ID | 200 / 404 |
| DELETE | `/tickets/{ticket_id}` | Delete a ticket | 204 / 404 |

### Ticket Fields

- `id`: Unique ticket identifier.
- `title`: Ticket title.
- `description`: Description of the issue.
- `status`: Ticket status (`open`, `in_progress`, or `closed`).
- `created_at`: Ticket creation timestamp.

Pydantic models validate incoming request data. Invalid inputs return HTTP 422.

## Day 4: PostgreSQL Database Integration

Replaced the in-memory ticket storage with PostgreSQL to ensure tickets remain available after application restarts.

### Features

- PostgreSQL database integration.
- SQLAlchemy ORM for database operations.
- Database connection and session management.
- Automatic creation of the `tickets` table during application startup.
- Persistent ticket storage.
- Ticket status updates.
- Ticket filtering by status.
- Separate PostgreSQL database for automated tests.

### Database Model

The `tickets` table contains the following columns:

| Column | Data Type | Description |
|---|---|---|
| `id` | Integer | Primary key and unique ticket ID |
| `title` | VARCHAR(255) | Ticket title |
| `description` | TEXT | Description of the issue |
| `status` | VARCHAR(50) | Current ticket status |
| `created_at` | TIMESTAMP | Ticket creation timestamp |

### Updated API Endpoints

| Method | Endpoint | Description | Status Code |
|---|---|---|---|
| POST | `/tickets` | Create a ticket | 201 |
| GET | `/tickets` | Retrieve all tickets | 200 |
| GET | `/tickets?status=open` | Filter tickets by status | 200 |
| GET | `/tickets/{ticket_id}` | Retrieve a ticket by ID | 200 / 404 |
| PUT | `/tickets/{ticket_id}` | Update ticket status | 200 / 404 / 422 |
| DELETE | `/tickets/{ticket_id}` | Delete a ticket | 204 / 404 |

### Supported Ticket Statuses

- `open`
- `in_progress`
- `closed`

### Example API Requests

**Create a Ticket**

```json
{
    "title": "Login Issue",
    "description": "Unable to log in to the company portal",
    "status": "open"
}
```

**Update Ticket Status**

```json
{
    "status": "in_progress"
}
```

**Filter Tickets**

```http
GET /tickets?status=open
```

## Day 5: LLM Integration with LangChain

Integrated Google's Gemini model with LangChain to automatically classify existing helpdesk tickets.

The classification endpoint retrieves a ticket from PostgreSQL, sends its title and description to Gemini, and returns a structured classification result.

### Features

- Integrated Gemini using `langchain-google-genai`.
- Used LangChain `PromptTemplate` for prompt management.
- Created a dedicated classification prompt in `prompts/classify.txt`.
- Used Pydantic models to define and validate structured output.
- Used `PydanticOutputParser` to parse and validate Gemini responses.
- Implemented automatic retry once for invalid structured output and rate-limit errors.
- Added clear error handling when classification cannot be completed.
- Added automated tests using mocked LLM responses.

### Classification Categories

| Field | Allowed Values | Description |
|---|---|---|
| `category` | IT, HR, Finance | Identifies the type of support request |
| `priority` | Low, Medium, High | Indicates the urgency of the ticket |
| `summary` | String | Provides a concise one-line ticket summary |

### Updated API Endpoint

| Method | Endpoint | Description | Status Code |
|---|---|---|---|
| POST | `/tickets/{ticket_id}/classify` | Classify an existing ticket using Gemini | 200 / 404 / 503 |

### Example API Request

```http
POST /tickets/1/classify
```

No request body is required. The endpoint uses the existing ticket ID to retrieve its title and description from PostgreSQL.

### Example Response

```json
{
    "category": "IT",
    "priority": "High",
    "summary": "User is unable to connect to the office Wi-Fi network."
}
```

### Classification Error Handling

- **404 Not Found:** Returned when the requested ticket does not exist.
- **503 Service Unavailable:** Returned when Gemini classification fails, including after the permitted retry.
- **Retry Mechanism:** The classifier retries once when the response contains invalid structured output or a rate-limit error.
- **API Key Handling:** The Gemini API key is loaded from the environment and is not hardcoded.

### Classification Evaluation

Five sample tickets covering IT, HR, and Finance were tested.

| Metric | Result |
|---|---|
| Total tickets tested | 5 |
| Correct category classifications | 5 |
| Category accuracy on sample | 100% |
| Sensible priority assessments | 5 |
| Sensible summaries | 5 |

Detailed test results and observations are available in `docs/classify_results.md`.

*Note: The evaluation uses five sample tickets and does not represent guaranteed accuracy on real-world tickets.*

## Day 6: RAG Part 1 – Document Ingestion

Added the foundation for Retrieval-Augmented Generation (RAG) by loading helpdesk knowledge documents, splitting them into smaller chunks, generating vector embeddings, and storing them in a persistent ChromaDB collection.

### Knowledge Documents

The `docs/knowledge/` directory contains five sample Markdown documents:

- `faq.md` – Frequently asked helpdesk questions.
- `leave_policy.md` – Example leave-policy information.
- `it_help_guide.md` – Common IT troubleshooting instructions.
- `expense_policy.md` – Example travel and expense guidance.
- `onboarding_guide.md` – New-employee onboarding information.

**Note:** The leave and expense policy documents are illustrative project data for demonstrating retrieval. They must not be treated as actual employer policies.

### Ingestion Pipeline

The root-level `ingest.py` script:

1. Loads Markdown documents from `docs/knowledge/`.
2. Splits documents using LangChain's `RecursiveCharacterTextSplitter`.
3. Uses a chunk size of approximately 500 characters and an overlap of 50 characters.
4. Generates embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
5. Stores document chunks in the persistent ChromaDB collection `helpdesk_knowledge`.
6. Stores source filename and chunk index as metadata.
7. Generates deterministic document IDs using the source filename and chunk content.
8. Synchronizes the collection by adding new chunks and removing outdated chunks.
9. Preserves existing chunks that have not changed, avoiding unnecessary re-embedding.

### Embeddings, Chunking, and Storage

- **Embeddings** convert text into numerical vectors that represent semantic meaning, allowing similarity search to find relevant passages even when query wording differs.
- **Chunking** breaks longer documents into focused passages rather than retrieving an entire document.
- **500-character chunk size** keeps retrieved passages focused and manageable.
- **50-character overlap** helps preserve context when relevant text crosses a chunk boundary.
- **ChromaDB** stores the vectors and metadata and supports similarity search.

The embedding model runs locally after its initial model download. No Gemini API key is required to run the Day 6 ingestion script.

### Run the Ingestion Script

Activate your virtual environment and install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the ingestion pipeline:

```bash
python ingest.py
```

The script creates the local `chroma_db/` directory and stores the embedded chunks in the `helpdesk_knowledge` collection.

### Sample Retrieval Queries

The script runs similarity searches for sample questions such as:

- `how many leave days`
- `reset my password`
- `claim travel expenses`

For each query, it prints matching chunk content and the source filename.

### Saved Retrieval Results

The sample search results are also saved to:

```text
docs/retrieval_results.md
```

This report contains the sample queries, matching document sources, chunk indexes, and retrieved content.

The report makes it possible to review and verify the retrieval results without running the script again.

### Incremental Synchronization and Duplicate Safety

The ingestion pipeline uses deterministic IDs to identify document chunks.

When `python ingest.py` runs:

- New chunks are added to ChromaDB.
- Existing unchanged chunks are preserved.
- Outdated chunks are removed when their source documents change.
- Repeated ingestion does not create duplicate chunks.

This incremental synchronization avoids clearing and rebuilding the entire collection on every run.

### Generated Data

The ChromaDB persistence directory is `chroma_db/`.

It is generated locally and excluded from Git through `.gitignore`. It does not need to be committed; running `python ingest.py` creates or updates it.

## Day 7: RAG Part 2 – Question Answering

Implemented Retrieval-Augmented Generation (RAG) question answering using the persistent ChromaDB knowledge base created during Day 6.

The `POST /ask` endpoint retrieves relevant document chunks and uses Google's Gemini model to generate answers grounded in the retrieved context.

### Features

- Added a dedicated question-answering service in `app/qa.py`.
- Reused the persistent ChromaDB collection `helpdesk_knowledge`.
- Retrieves the top 3 most relevant document chunks for each question.
- Uses Gemini through LangChain to generate context-based answers.
- Added a dedicated prompt in `prompts/ask.txt`.
- Restricts answers to the retrieved knowledge-base context.
- Returns exactly `I don't know` when no supporting answer is available.
- Returns source filenames alongside generated answers.
- Handles missing API keys and Gemini failures with HTTP 503.
- Validates empty and whitespace-only questions with HTTP 422.

### Question Answering API

| Method | Endpoint | Description | Status Code |
|---|---|---|---|
| POST | `/ask` | Answer a question using the company knowledge base | 200 / 422 / 503 |

### Example API Request

```json
{
    "question": "How many paid annual leave days do employees receive?"
}
```

### Example API Response

```json
{
    "answer": "Employees receive 18 paid annual leave days per calendar year.",
    "sources": [
        "leave_policy.md"
    ]
}
```

### Question Answering Workflow

1. Receives a question through the `/ask` endpoint.
2. Searches the persistent ChromaDB collection.
3. Retrieves the top 3 relevant document chunks.
4. Combines the retrieved chunks into context.
5. Sends the context and question to Gemini using the QA prompt.
6. Returns the generated answer and source filenames.
7. Returns `I don't know` when no documents are retrieved or Gemini cannot support an answer from the supplied context.

### Out-of-Scope Question Handling

The assistant must not invent answers or use outside knowledge.

For questions not supported by the knowledge base, it returns:

```json
{
    "answer": "I don't know",
    "sources": []
}
```

### Question Answering Evaluation

Ten questions were tested against the knowledge base: seven in-scope questions and three out-of-scope questions.

| Metric | Result |
|---|---|
| Total questions tested | 10 |
| Supported questions | 7 |
| Unsupported questions | 3 |
| Supported questions answered correctly | 7 |
| Unsupported questions correctly rejected | 3 |
| Overall evaluation result | 10/10 passed |

Detailed questions, actual answers, source filenames, and evaluation results are available in `docs/ask_results.md`.

*Note: This is a 10-question sample evaluation, not a guarantee of accuracy on all possible questions. One supported answer included an additional retrieved source that was not necessary to support the answer.*

### Automated Tests

Added `tests/test_ask.py` with mocked vector-store and Gemini responses.

The tests cover:

- Successful question answering.
- Source filename extraction.
- Retrieval of exactly 3 chunks.
- Empty question validation.
- Whitespace-only question validation.
- Empty knowledge-base handling.
- Gemini returning `I don't know`.
- Missing Gemini API key.
- Gemini failure handling.

All 7 Day 7 automated tests passed without making real Gemini API calls.

## Day 8: Agent Workflow with LangGraph

Implemented an agent workflow using LangGraph to classify incoming helpdesk messages and route them to the appropriate processing path.

The workflow integrates Gemini for message classification, reuses the existing Day 7 RAG pipeline for answering questions, and creates support tickets in PostgreSQL when users report issues.

### Features

- Integrated LangGraph using `StateGraph`.
- Defined a shared workflow state using Python `TypedDict`.
- Implemented three workflow nodes: `classify`, `answer_from_docs`, and `create_ticket`.
- Used Gemini to classify incoming messages as `question` or `issue`.
- Implemented conditional routing based on the classification result.
- Reused the existing Day 7 RAG implementation for question answering.
- Integrated PostgreSQL ticket creation for reported issues.
- Added database session handling, commit, rollback, and cleanup.
- Added automated tests for both workflow paths using mocked classification and database operations.

### Workflow Architecture

The workflow consists of three nodes connected through conditional edges.

```text
                    START
                      |
                      v
                  classify
                      |
              Conditional Routing
                 /          \
                /            \
         question              issue
             |                   |
             v                   v
      answer_from_docs      create_ticket
             |                   |
             v                   v
            END                 END
```

### Workflow State

The `HelpdeskState` TypedDict maintains the information shared between workflow nodes.

| Field | Data Type | Description |
|---|---|---|
| `question` | String | Original user message |
| `category` | String | Classification result (`question` or `issue`) |
| `answer` | String | Answer generated using the RAG pipeline |
| `ticket_id` | Integer or None | ID of the created support ticket |

### Workflow Nodes

| Node | Responsibility |
|---|---|
| `classify` | Classifies the incoming message using Gemini |
| `answer_from_docs` | Retrieves relevant knowledge and generates an answer using the Day 7 RAG pipeline |
| `create_ticket` | Creates a new support ticket in PostgreSQL |

### Conditional Routing

The workflow starts with the `classify` node and routes messages based on their category.

- **Question:** `classify` → `answer_from_docs` → END
- **Issue:** `classify` → `create_ticket` → END

The workflow uses a conditional edge to select the appropriate node.

### Workflow Execution

The compiled LangGraph workflow is invoked using an initial state:

```python
from app.graph import helpdesk_graph

result = helpdesk_graph.invoke({
    "question": "How do I reset my company password?",
    "category": "",
    "answer": "",
    "ticket_id": None
})

print("Category:", result["category"])
print("Answer:", result["answer"])
print("Ticket ID:", result["ticket_id"])
```

### Workflow Evaluation

Three real messages were tested using the Gemini-powered workflow.

| Test Case | Input | Classification | Result |
|---|---|---|---|
| 1 | Password reset process | question | RAG answer returned |
| 2 | Company VPN troubleshooting | question | RAG answer returned |
| 3 | Laptop Wi-Fi connectivity issue | issue | PostgreSQL ticket created |

### Ticket Verification

The issue workflow successfully created a ticket in PostgreSQL.

| Field | Result |
|---|---|
| Ticket ID | 10 |
| Title | Laptop Wi-Fi connectivity issue |
| Status | open |
| Database verification | Successful |

The generated ticket was independently retrieved from PostgreSQL to verify that it was persisted successfully.

### Automated Tests

Added `tests/test_graph.py` to verify both workflow paths.

The tests cover:

- Question classification and routing to the RAG node.
- Returning the generated answer.
- Ensuring no ticket is created for questions.
- Issue classification and routing to the ticket creation node.
- Verifying ticket title, description, and status.
- Ensuring the database session is closed.
- Ensuring the RAG node is not executed for issues.

Both workflow tests passed using mocked classification and database operations without requiring real Gemini API calls or database inserts.

### Workflow Documentation

Detailed architecture and execution results are available in:

- `docs/graph_workflow.md`
- `docs/graph_results.md`

---

## Running the Application

Start the FastAPI development server:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### API Documentation

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

Use Swagger UI to create tickets, retrieve ticket IDs, test the classification endpoint, and ask questions using `POST /ask`.

**Note:** The LangGraph workflow is currently invoked separately through `app.graph`. It is not exposed as a FastAPI endpoint.

## Running the LangGraph Workflow

The LangGraph workflow can be executed directly from Python.

```python
from app.graph import helpdesk_graph

result = helpdesk_graph.invoke({
    "question": "My laptop is not connecting to Wi-Fi.",
    "category": "",
    "answer": "",
    "ticket_id": None
})

print("Category:", result["category"])
print("Answer:", result["answer"])
print("Ticket ID:", result["ticket_id"])
```

**Important:** Running an issue message through the workflow creates a real ticket in the configured PostgreSQL application database.

## Running Automated Tests

Ensure PostgreSQL is running and the `helpdesk_test` database exists.

Run the test suite:

```bash
python -m pytest -v
```

Tests use the separate `helpdesk_test` database to avoid modifying application data. Gemini responses and workflow classification are mocked in the relevant automated tests.

### Test Coverage

#### Ticket API Tests

- Ticket creation.
- Retrieving all tickets.
- Retrieving a ticket by ID.
- Handling non-existent tickets.
- Ticket deletion.
- Invalid ticket status validation.
- Updating ticket status.
- Handling updates for non-existent tickets.
- Filtering tickets by status.

#### LLM Classification Tests

- Successful ticket classification.
- Classification of non-existent tickets.
- Classification error handling.
- Retry after invalid LLM output.
- Retry after rate-limit errors.
- Clear error handling when retries fail.

#### Day 6 – RAG Ingestion Tests

- Loading knowledge documents and validating source metadata.
- Splitting documents into chunks within the configured chunk size.
- Verifying chunk metadata and chunk indexes.
- Ensuring repeated ingestion does not create duplicate chunks.
- Verifying source metadata in the vector store.

#### Day 7 – RAG Question Answering Tests

- Successful question answering with mocked Gemini responses.
- Source filename extraction.
- Top 3 document retrieval.
- Empty and whitespace-only question validation.
- Empty knowledge-base handling.
- Unsupported question handling.
- Missing Gemini API key handling.
- Gemini failure handling.

#### Day 8 – LangGraph Workflow Tests

- Question classification and conditional routing.
- RAG execution for questions.
- Issue classification and conditional routing.
- PostgreSQL ticket creation logic using a mocked database session.
- Ticket ID propagation through workflow state.
- Ensuring the RAG node is not executed for issues.

### Test Results

The complete project test suite was executed successfully.

```text
28 passed in 63.59s
```

The test suite includes the existing API, classification, ingestion, and RAG tests, along with the two new LangGraph workflow tests.

## Error Handling

The API uses appropriate HTTP status codes:

| Status Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Resource deleted |
| 404 | Ticket not found |
| 422 | Request validation error |
| 503 | Classification or question-answering service unavailable |

## Development Workflow

Development tasks are organized using separate Git branches.

Each day's implementation is developed independently and can be merged into the `main` branch after testing and verification.

## Author

Developed as part of the Helpdesk AI learning project.

# Helpdesk AI – Gemini-Powered IT Support Assistant

## Project Description

Helpdesk AI is a Python-based project that demonstrates the development of an AI-powered IT support assistant and a REST API for managing helpdesk support tickets.

The project uses Google's Gemini API to answer IT helpdesk-related queries. It also provides a FastAPI-based ticket management system backed by PostgreSQL for persistent storage.

The project covers LLM integration, prompt engineering, REST API development, database integration, input validation, error handling, and automated testing.

## Tech Stack

- **Language:** Python
- **LLM:** Google Gemini
- **API Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Data Validation:** Pydantic
- **Environment Management:** python-dotenv
- **Testing:** Pytest, HTTPX
- **Database Driver:** psycopg2-binary

## Project Structure

```text
helpdesk-ai/
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── models.py
│   └── main.py
│
├── tests/
│   ├── __init__.py
│   └── test_tickets.py
│
├── .env                  # Environment variables (not committed)
├── .gitignore
├── llm_hello.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jainharsh003/helpdesk-ai.git
cd helpdesk-ai
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
```

**macOS / Linux:**

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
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

### Run the application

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
| `description` | TEXT | Ticket description |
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

**Create a ticket**

```json
{
    "title": "Login Issue",
    "description": "Unable to log in to the company portal",
    "status": "open"
}
```

**Update ticket status**

```json
{
    "status": "in_progress"
}
```

**Filter tickets**

```http
GET /tickets?status=open
```

## Running the Application

Start the FastAPI development server:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### API Documentation

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Running Automated Tests

Ensure PostgreSQL is running and the `helpdesk_test` database exists.

Run the test suite:

```bash
pytest -v
```

Alternatively:

```bash
python -m pytest -v
```

Tests use the separate `helpdesk_test` database to avoid modifying application data.

### Test Coverage

- Ticket creation.
- Retrieving all tickets.
- Retrieving a ticket by ID.
- Handling non-existent tickets.
- Ticket deletion.
- Invalid ticket status validation.
- Updating ticket status.
- Handling updates for non-existent tickets.
- Filtering tickets by status.

## Error Handling

The API uses appropriate HTTP status codes:

| Status Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Resource deleted |
| 404 | Ticket not found |
| 422 | Request validation error |

## Development Workflow

Development tasks are organized using separate Git branches.

Each day's implementation is developed independently and can be merged into the `main` branch after testing and verification.

## Author

Developed as part of the Helpdesk AI learning project.
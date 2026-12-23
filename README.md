# Helpdesk AI – Gemini-Powered IT Support Assistant

## Project Description

Helpdesk AI is a Python-based application that uses Google's Gemini Large Language Model (LLM) to answer IT helpdesk-related queries.

The application sends user questions to Gemini along with a predefined system prompt that instructs the model to behave as a helpful IT helpdesk assistant. It generates clear and concise responses to technical questions.

This project demonstrates fundamental LLM concepts, including system prompts, tokens, context windows, temperature settings, API integration, environment variable management, and error handling with retry mechanisms.

## Key Features

- Integration with Google's Gemini API.
- System prompt-based AI assistant behaviour.
- User-defined questions through command-line arguments.
- Configurable temperature (0 and 1) to experiment with response variation.
- Secure API key management using environment variables.
- Retry mechanism for temporary API failures.
- Basic exception handling.

---
## Project Structure

```text
helpdesk-ai/
│
├── .venv/              # Python virtual environment (not committed)
├── .env                # Environment variables (not committed)
├── .gitignore          # Files excluded from Git
├── llm_hello.py        # Main application
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd helpdesk-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the root directory of the project.

Add the following variable:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Important:** Never share your API key or commit your `.env` file to GitHub.

## How to Run the Application

The application accepts a question and an optional temperature parameter.

### Run with temperature 0

```bash
python llm_hello.py "How can I reset my company password?" --temperature 0
```

### Run with temperature 1

```bash
python llm_hello.py "How can I reset my company password?" --temperature 1
```

### Run without specifying temperature

```bash
python llm_hello.py "How can I reset my company password?"
```

The default temperature is `0.0`.

## Configuration

| Parameter | Description |
|---|---|
| `GEMINI_API_KEY` | API key used to authenticate with Gemini |
| `temperature` | Controls variation in generated responses |
| `system_instruction` | Defines the role and behaviour of the AI assistant |
| `model` | Specifies the Gemini model used for generation |

The model identifier is configured in `llm_hello.py` and must be supported by the Gemini API.

## Error Handling

The application includes basic error handling for API requests.

It also configures retries for selected temporary HTTP errors, such as:

- 429 – Too Many Requests
- 500 – Internal Server Error
- 502 – Bad Gateway
- 503 – Service Unavailable
- 504 – Gateway Timeout


## Author

Developed as part of the Helpdesk AI learning project.



## Day 2: REST API with FastAPI

Implemented a REST API for managing helpdesk support tickets using FastAPI. Tickets are temporarily stored in an in-memory Python list.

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

Pydantic models validate incoming ticket data. Invalid inputs return HTTP 422.

### Start the API

Activate the virtual environment and install dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the development server:

```powershell
python -m uvicorn app.main:app --reload
```

### API Documentation

Interactive Swagger documentation is available at:

`http://127.0.0.1:8000/docs`

### Run Tests

```powershell
python -m pytest -v
```

Tests cover ticket creation, listing, retrieval, missing tickets, deletion and invalid input.

### Current Storage

Tickets are stored in memory using a Python list. Data is lost when the application restarts. Database persistence will be introduced in a later development stage.
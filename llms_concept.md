## LLM Concepts: Tokens, Context Window and Temperature

### 1. Tokens
Tokens are the small units of text that an LLM processes. A token can represent a complete word, part of a word, or punctuation. Models process input and generate output in tokens.

### 2. Context Window
The context window is the maximum amount of information, measured in tokens, that an LLM can process during a single interaction. It includes the input instructions, user prompt, conversation history and generated response.

### 3. Temperature
Temperature controls the randomness and variation in an LLM's generated responses.

- **Temperature 0:** Generally produces more consistent and predictable responses.
- **Temperature 1:** Allows more variation and potentially more creative responses.

### 4. Temperature Experiment: 0 vs 1

I tested the same prompt using two different temperature settings:

| Parameter | Temperature 0 | Temperature 1 |
|---|---|---|
| Response consistency | Generally higher | Generally lower |
| Response variation | Usually lower | Usually higher |
| Predictability | More predictable | Less predictable |

**Observation:** Temperature 0 generally produces more consistent answers, whereas temperature 1 allows greater variation in wording and responses. The actual difference depends on the model and the prompt.

*Note: The actual Gemini responses generated during testing should be recorded here to demonstrate the experiment.*

(.venv) PS C:\Users\Harsh Jain\helpdesk-ai> python -u .\llm_hello.py "Hello Gemini, How are you?" --temperature 0

Gemini Response:
Hello! I'm doing well, thank you for asking. How can I assist you with any IT or technical issues today?



(.venv) PS C:\Users\Harsh Jain\helpdesk-ai> python -u .\llm_hello.py "Hello Gemini, How are you?" --temperature 1

Gemini Response:
Hello! I'm doing well, thank you. How can I assist you with your IT questions or technical issues today?



## Key Concepts

### 1. Path Parameters vs Query Parameters

Path parameters and query parameters are used to pass information through API URLs, but they serve different purposes.

**Path Parameters**

Path parameters are part of the URL path and are generally used to identify a specific resource.

Example:

```http
GET /tickets/5
```

FastAPI implementation:

```python
@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    return {"ticket_id": ticket_id}
```

Here:
- `ticket_id` is a path parameter.
- The value `5` identifies the specific ticket.
- Path parameters are defined using `{}` in the route.

**Query Parameters**

Query parameters are added after `?` in the URL and are generally used to filter, sort, or customize the requested data.

Example:

```http
GET /tickets?status=open
```

FastAPI implementation:

```python
@app.get("/tickets")
def get_tickets(status: str | None = None):
    if status:
        return [
            ticket for ticket in tickets
            if ticket.status == status
        ]

    return tickets
```

Here:
- `status` is a query parameter.
- `?` separates the URL path from query parameters.
- `status=open` filters tickets based on their status.
- The parameter is optional because its default value is `None`.

**Comparison**

| Feature | Path Parameter | Query Parameter |
|---|---|---|
| Purpose | Identify a resource | Filter or customize results |
| URL example | `/tickets/5` | `/tickets?status=open` |
| Syntax | `{ticket_id}` | `?status=open` |
| Common use | Get a specific ticket | Filter tickets by status |

**In this project:**
- `/tickets/{ticket_id}` uses a path parameter to retrieve or delete a specific ticket.
- `/tickets?status=open` could use a query parameter to filter tickets by status. This is an example of an optional extension to the current API.

### 2. How Pydantic Validates Input

Pydantic is a Python library used for data validation and data parsing. FastAPI integrates Pydantic to validate incoming request data automatically.

In this project, Pydantic's `BaseModel` is used to define the structure of incoming ticket data.

**TicketCreate Model**

```python
from typing import Literal
from pydantic import BaseModel

TicketStatus = Literal["open", "in_progress", "closed"]

class TicketCreate(BaseModel):
    title: str
    description: str
    status: TicketStatus = "open"
```

**How validation works:**

1. A client sends JSON data to the `POST /tickets` endpoint.
2. FastAPI reads the request body.
3. Pydantic validates the incoming data against the `TicketCreate` model.
4. It checks required fields, data types, and allowed status values.
5. If the data is valid, FastAPI passes a validated `TicketCreate` object to the endpoint function.
6. If validation fails, FastAPI automatically returns HTTP `422 Unprocessable Content` with validation error details.

**Example of valid input:**

```json
{
    "title": "Login issue",
    "description": "Unable to log in",
    "status": "open"
}
```

This request passes validation because all required fields are present and the status is allowed.

**Example with missing status:**

```json
{
    "title": "Login issue",
    "description": "Unable to log in"
}
```

This is also valid because the status has a default value of `"open"`.

**Example of invalid input:**

```json
{
    "title": "Login issue",
    "description": "Unable to log in",
    "status": "pending"
}
```

This request fails validation because `"pending"` is not one of the allowed values.

FastAPI returns:

```http
422 Unprocessable Content
```

**Benefits of Pydantic validation:**

- Prevents invalid data from entering the application.
- Ensures incoming data follows the expected structure.
- Checks data types and allowed values.
- Reduces the need for manual validation code.
- Provides detailed validation errors automatically.

**In this project:** `TicketCreate` validates incoming ticket data, while `Ticket` defines the complete ticket structure, including the server-generated ID and creation timestamp.
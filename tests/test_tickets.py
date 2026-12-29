
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.database import Base, get_db
from app import models
from app.main import app
from app.classifier import (
    TicketClassification,
    ClassificationError,
    classify_ticket
)


# Load environment variables
load_dotenv()

# Read the separate test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError("TEST_DATABASE_URL is missing from .env")


# Create a separate engine for testing
test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Create test database tables once
@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


# Provide a test database session to API requests
def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


# Override the application's database dependency
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


# Clear test records before and after each test
@pytest.fixture(autouse=True)
def reset_tickets(setup_test_database):
    db = TestingSessionLocal()

    try:
        db.query(models.Ticket).delete()
        db.commit()

        yield

        db.query(models.Ticket).delete()
        db.commit()
    finally:
        db.close()


# Test 1: Create a ticket
def test_create_ticket():
    response = client.post(
        "/tickets",
        json={
            "title": "Login issue",
            "description": "Unable to log in",
            "status": "open"
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Login issue"
    assert response.json()["status"] == "open"
    assert response.json()["id"] is not None


# Test 2: List all tickets
def test_list_tickets():
    client.post(
        "/tickets",
        json={
            "title": "Email issue",
            "description": "Email is not working",
            "status": "open"
        }
    )

    response = client.get("/tickets")

    assert response.status_code == 200
    assert len(response.json()) == 1


# Test 3: Get a ticket by ID
def test_get_ticket():
    create_response = client.post(
        "/tickets",
        json={
            "title": "Password issue",
            "description": "Unable to reset password",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id


# Test 4: Get a missing ticket
def test_get_missing_ticket():
    response = client.get("/tickets/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


# Test 5: Delete a ticket
def test_delete_ticket():
    create_response = client.post(
        "/tickets",
        json={
            "title": "Network issue",
            "description": "Internet is not working",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    response = client.delete(f"/tickets/{ticket_id}")

    assert response.status_code == 204

    get_response = client.get(f"/tickets/{ticket_id}")

    assert get_response.status_code == 404


# Test 6: Invalid ticket status during creation
def test_invalid_ticket_status():
    response = client.post(
        "/tickets",
        json={
            "title": "Printer issue",
            "description": "Printer is not working",
            "status": "pending"
        }
    )

    assert response.status_code == 422


# Test 7: Update ticket status
def test_update_ticket_status():
    create_response = client.post(
        "/tickets",
        json={
            "title": "Login issue",
            "description": "Unable to log in",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    response = client.put(
        f"/tickets/{ticket_id}",
        json={"status": "closed"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "closed"


# Test 8: Update a missing ticket
def test_update_missing_ticket():
    response = client.put(
        "/tickets/999",
        json={"status": "closed"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


# Test 9: Invalid status during update
def test_invalid_status_update():
    create_response = client.post(
        "/tickets",
        json={
            "title": "Network issue",
            "description": "Internet is not working",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    response = client.put(
        f"/tickets/{ticket_id}",
        json={"status": "pending"}
    )

    assert response.status_code == 422


# Test 10: Filter tickets by status
def test_filter_tickets_by_status():
    client.post(
        "/tickets",
        json={
            "title": "Open ticket",
            "description": "This ticket is open",
            "status": "open"
        }
    )

    client.post(
        "/tickets",
        json={
            "title": "Closed ticket",
            "description": "This ticket is closed",
            "status": "closed"
        }
    )

    response = client.get("/tickets?status=open")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "open"


# Test 11: Successfully classify an existing ticket
def test_classify_ticket_success(monkeypatch):
    create_response = client.post(
        "/tickets",
        json={
            "title": "Wi-Fi issue",
            "description": "Unable to connect to office Wi-Fi",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    expected_result = TicketClassification(
        category="IT",
        priority="High",
        summary="Employee cannot connect to office Wi-Fi."
    )

    def mock_classify_ticket(title, description):
        return expected_result

    monkeypatch.setattr(
        "app.main.classify_ticket",
        mock_classify_ticket
    )

    response = client.post(
        f"/tickets/{ticket_id}/classify"
    )

    assert response.status_code == 200
    assert response.json() == expected_result.model_dump()


# Test 12: Classify a missing ticket
def test_classify_missing_ticket(monkeypatch):
    def mock_classify_ticket(title, description):
        raise AssertionError("Classifier should not be called")

    monkeypatch.setattr(
        "app.main.classify_ticket",
        mock_classify_ticket
    )

    response = client.post("/tickets/999/classify")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


# Test 13: Handle classification failure
def test_classification_error(monkeypatch):
    create_response = client.post(
        "/tickets",
        json={
            "title": "Email issue",
            "description": "Unable to access email",
            "status": "open"
        }
    )

    ticket_id = create_response.json()["id"]

    def mock_classify_ticket(title, description):
        raise ClassificationError("Gemini classification failed.")

    monkeypatch.setattr(
        "app.main.classify_ticket",
        mock_classify_ticket
    )

    response = client.post(
        f"/tickets/{ticket_id}/classify"
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Gemini classification failed."


# Test 14: Retry when Gemini returns invalid JSON
def test_classifier_retries_invalid_output(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    responses = [
        "This is not valid JSON",
        '{"category": "IT", "priority": "High", "summary": "Wi-Fi failure."}'
    ]

    calls = {"count": 0}

    def fake_invoke(prompt_value):
        response = responses[calls["count"]]
        calls["count"] += 1

        return AIMessage(content=response)

    monkeypatch.setattr(
        "app.classifier.ChatGoogleGenerativeAI",
        lambda **kwargs: RunnableLambda(fake_invoke)
    )

    result = classify_ticket(
        "Wi-Fi issue",
        "Cannot connect to Wi-Fi"
    )

    assert result.category == "IT"
    assert result.priority == "High"
    assert calls["count"] == 2


# Test 15: Retry when Gemini returns a rate-limit error
def test_classifier_retries_rate_limit(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    calls = {"count": 0}

    class RateLimitError(Exception):
        status_code = 429

    def fake_invoke(prompt_value):
        calls["count"] += 1

        if calls["count"] == 1:
            raise RateLimitError("Rate limit exceeded")

        return AIMessage(
            content='{"category": "HR", "priority": "Low", "summary": "Leave request."}'
        )

    monkeypatch.setattr(
        "app.classifier.ChatGoogleGenerativeAI",
        lambda **kwargs: RunnableLambda(fake_invoke)
    )

    result = classify_ticket(
        "Leave request",
        "Need leave approval"
    )

    assert result.category == "HR"
    assert calls["count"] == 2


# Test 16: Return a clear error after retry also fails
def test_classifier_fails_after_retry(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    calls = {"count": 0}

    def fake_invoke(prompt_value):
        calls["count"] += 1

        return AIMessage(content="Invalid JSON response")

    monkeypatch.setattr(
        "app.classifier.ChatGoogleGenerativeAI",
        lambda **kwargs: RunnableLambda(fake_invoke)
    )

    with pytest.raises(
        ClassificationError,
        match="failed after one retry"
    ):
        classify_ticket(
            "Wi-Fi issue",
            "Cannot connect"
        )

    assert calls["count"] == 2


import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app import models
from app.main import app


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

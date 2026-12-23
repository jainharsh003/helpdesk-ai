
import pytest

from fastapi.testclient import TestClient
from app.main import app, tickets


client = TestClient(app)


# Clear ticket storage before and after each test
@pytest.fixture(autouse=True)
def reset_tickets():
    tickets.clear()
    yield
    tickets.clear()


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


# Additional test: Invalid ticket status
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

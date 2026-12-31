
import os

import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from app.main import app
from app import qa


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_documents():
    return [
        Document(
            page_content="Employees receive 18 paid annual leave days.",
            metadata={"source": "docs/knowledge/leave_policy.md"},
        ),
        Document(
            page_content="Employees receive 10 sick leave days.",
            metadata={"source": "docs/knowledge/leave_policy.md"},
        ),
        Document(
            page_content="Leave requests require reporting manager approval.",
            metadata={"source": "docs/knowledge/leave_policy.md"},
        ),
    ]


class FakeVectorStore:
    def __init__(self, documents):
        self.documents = documents
        self.requested_k = None

    def similarity_search(self, question, k):
        self.requested_k = k
        return self.documents[:k]


def test_ask_returns_answer_and_sources(
    client, monkeypatch, sample_documents
):
    vector_store = FakeVectorStore(sample_documents)

    monkeypatch.setattr(
        qa,
        "create_vector_store",
        lambda: vector_store,
    )
    monkeypatch.setattr(qa, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        qa,
        "ChatGoogleGenerativeAI",
        lambda **kwargs: RunnableLambda(
            lambda inputs: "Employees receive 18 paid annual leave days."
        ),
    )
    monkeypatch.setattr(os, "getenv", lambda key: "fake-api-key")

    response = client.post(
        "/ask",
        json={"question": "How many annual leave days are available?"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Employees receive 18 paid annual leave days.",
        "sources": ["leave_policy.md"],
    }
    assert vector_store.requested_k == 3


@pytest.mark.parametrize(
    "question",
    ["", "   "],
)
def test_ask_rejects_empty_question(client, question):
    response = client.post(
        "/ask",
        json={"question": question},
    )

    assert response.status_code == 422


def test_ask_returns_unknown_when_no_documents(
    client, monkeypatch
):
    vector_store = FakeVectorStore([])

    monkeypatch.setattr(
        qa,
        "create_vector_store",
        lambda: vector_store,
    )
    monkeypatch.setattr(qa, "load_dotenv", lambda *args, **kwargs: None)

    response = client.post(
        "/ask",
        json={"question": "What is the company's annual revenue?"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "I don't know",
        "sources": [],
    }


def test_ask_returns_unknown_when_gemini_does_not_know(
    client, monkeypatch, sample_documents
):
    monkeypatch.setattr(
        qa,
        "create_vector_store",
        lambda: FakeVectorStore(sample_documents),
    )
    monkeypatch.setattr(qa, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        qa,
        "ChatGoogleGenerativeAI",
        lambda **kwargs: RunnableLambda(
            lambda inputs: "I don't know"
        ),
    )
    monkeypatch.setattr(os, "getenv", lambda key: "fake-api-key")

    response = client.post(
        "/ask",
        json={"question": "What is the company's annual revenue?"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "I don't know",
        "sources": [],
    }


def test_ask_returns_503_when_api_key_is_missing(
    client, monkeypatch, sample_documents
):
    monkeypatch.setattr(
        qa,
        "create_vector_store",
        lambda: FakeVectorStore(sample_documents),
    )
    monkeypatch.setattr(qa, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setattr(os, "getenv", lambda key: None)

    response = client.post(
        "/ask",
        json={"question": "How many annual leave days are available?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "GEMINI_API_KEY is not configured."


def test_ask_returns_503_when_question_answering_fails(
    client, monkeypatch, sample_documents
):
    monkeypatch.setattr(
        qa,
        "create_vector_store",
        lambda: FakeVectorStore(sample_documents),
    )
    monkeypatch.setattr(qa, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setattr(os, "getenv", lambda key: "fake-api-key")

    def raise_error(**kwargs):
        raise RuntimeError("Simulated Gemini failure")

    monkeypatch.setattr(qa, "ChatGoogleGenerativeAI", raise_error)

    response = client.post(
        "/ask",
        json={"question": "How many annual leave days are available?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Question answering failed."

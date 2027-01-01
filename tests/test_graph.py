import app.graph as graph_module


def initial_state(question):
    return {
        "question": question,
        "category": "",
        "answer": "",
        "ticket_id": None,
    }


def test_question_routes_to_rag(monkeypatch):
    monkeypatch.setattr(
        graph_module,
        "classify_message",
        lambda message: "question",
    )

    monkeypatch.setattr(
        graph_module,
        "answer_question",
        lambda question: {
            "answer": "You can reset your password from account settings.",
            "sources": ["password_guide.pdf"],
        },
    )

    result = graph_module.helpdesk_graph.invoke(
        initial_state("How do I reset my password?")
    )

    assert result["category"] == "question"
    assert result["answer"] == (
        "You can reset your password from account settings."
    )
    assert result["ticket_id"] is None


def test_issue_routes_to_ticket_creation(monkeypatch):
    monkeypatch.setattr(
        graph_module,
        "classify_message",
        lambda message: "issue",
    )

    monkeypatch.setattr(
        graph_module,
        "answer_question",
        lambda question: (_ for _ in ()).throw(
            AssertionError("RAG should not run for an issue.")
        ),
    )

    class FakeSession:
        def __init__(self):
            self.ticket = None
            self.closed = False

        def add(self, ticket):
            self.ticket = ticket

        def commit(self):
            self.ticket.id = 123

        def refresh(self, ticket):
            pass

        def rollback(self):
            pass

        def close(self):
            self.closed = True

    fake_db = FakeSession()

    monkeypatch.setattr(
        graph_module,
        "SessionLocal",
        lambda: fake_db,
    )

    message = "My laptop is not connecting to Wi-Fi."

    result = graph_module.helpdesk_graph.invoke(
        initial_state(message)
    )

    assert result["category"] == "issue"
    assert result["ticket_id"] == 123
    assert result["answer"] == ""

    assert fake_db.ticket.title == message
    assert fake_db.ticket.description == message
    assert fake_db.ticket.status == "open"
    assert fake_db.closed is True
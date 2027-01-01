
import os
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Ticket
from app.qa import answer_question


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class HelpdeskState(TypedDict):
    question: str
    category: str
    answer: str
    ticket_id: int | None


def classify_message(message: str) -> Literal["question", "issue"]:
    """Classify a user message as a question or a support issue."""

    load_dotenv(PROJECT_ROOT / ".env")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    model = ChatGoogleGenerativeAI(
        model="gemini-4-hydrogen",
        google_api_key=api_key,
        temperature=0,
        max_retries=3,
    )

    prompt = f"""
    Classify the following helpdesk message into exactly one category:

    - question: The user is asking for information or instructions.
    - issue: The user is reporting a problem, error, failure, or requesting
      technical support.

    Return only one word: question or issue.

    Message: {message}
    """

    response = model.invoke(prompt)
    content = response.content

    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text", ""))

        result = " ".join(text_parts)
    else:
        result = str(content)

    result = result.strip().lower().rstrip(".")

    if result not in ("question", "issue"):
        raise ValueError(f"Unexpected classification result: {result}")

    return result


def classify(state: HelpdeskState) -> dict:
    """Determine which workflow path should handle the message."""

    category = classify_message(state["question"])
    return {"category": category}


def answer_from_docs(state: HelpdeskState) -> dict:
    """Answer a question using the existing Day 7 RAG implementation."""

    result = answer_question(state["question"])
    return {"answer": result["answer"]}


def create_ticket(state: HelpdeskState) -> dict:
    """Create a support ticket in PostgreSQL."""

    question = state["question"].strip()

    db: Session = SessionLocal()

    try:
        ticket = Ticket(
            title=question[:255],
            description=question,
            status="open",
        )

        db.add(ticket)
        db.commit()
        db.refresh(ticket)

        return {"ticket_id": ticket.id}

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def route_message(state: HelpdeskState) -> Literal[
    "answer_from_docs", "create_ticket"
]:
    """Route the message based on its classification."""

    if state["category"] == "question":
        return "answer_from_docs"

    return "create_ticket"


def build_graph():
    """Build and compile the LangGraph helpdesk workflow."""

    workflow = StateGraph(HelpdeskState)

    workflow.add_node("classify", classify)
    workflow.add_node("answer_from_docs", answer_from_docs)
    workflow.add_node("create_ticket", create_ticket)

    workflow.add_edge(START, "classify")

    workflow.add_conditional_edges(
        "classify",
        route_message,
        {
            "answer_from_docs": "answer_from_docs",
            "create_ticket": "create_ticket",
        },
    )

    workflow.add_edge("answer_from_docs", END)
    workflow.add_edge("create_ticket", END)

    return workflow.compile()


helpdesk_graph = build_graph()

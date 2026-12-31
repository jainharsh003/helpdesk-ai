
from datetime import datetime
from typing import Literal
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy.orm import Session

from app.database import get_db, Base, engine
from app.models import Ticket as TicketModel
from app.classifier import (
    classify_ticket,
    ClassificationError,
    TicketClassification
)

from app.qa import answer_question, AskError

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Helpdesk AI API",
    description="REST API for managing helpdesk support tickets.",
    version="2.0.0",
    lifespan=lifespan
)


# Allowed ticket statuses
TicketStatus = Literal["open", "in_progress", "closed"]


# Model for incoming ticket data
class TicketCreate(BaseModel):
    title: str
    description: str
    status: TicketStatus = "open"


# Model for updating ticket status
class TicketStatusUpdate(BaseModel):
    status: TicketStatus


# Response model for tickets
class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    status: TicketStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Request model for RAG question answering
class AskRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty.")

        return value


# Response model for RAG question answering
class AskResponse(BaseModel):
    answer: str
    sources: list[str]


# POST: Create a ticket
@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db)
):
    new_ticket = TicketModel(
        title=ticket_data.title,
        description=ticket_data.description,
        status=ticket_data.status
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket


# GET: List all tickets, optionally filtered by status
@app.get("/tickets", response_model=list[TicketResponse])
def get_all_tickets(
    status: TicketStatus | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(TicketModel)

    if status is not None:
        query = query.filter(TicketModel.status == status)

    tickets = query.all()

    return tickets


# GET: Get a ticket by ID
@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = db.query(TicketModel).filter(
        TicketModel.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# PUT: Update ticket status
@app.put("/tickets/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    ticket = db.query(TicketModel).filter(
        TicketModel.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    ticket.status = ticket_data.status

    db.commit()
    db.refresh(ticket)

    return ticket


# DELETE: Delete a ticket by ID
@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = db.query(TicketModel).filter(
        TicketModel.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    db.delete(ticket)
    db.commit()

    return None


# POST: Classify an existing ticket using Gemini + LangChain
@app.post(
    "/tickets/{ticket_id}/classify",
    response_model=TicketClassification
)
def classify_existing_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    # Retrieve ticket from PostgreSQL
    ticket = db.query(TicketModel).filter(
        TicketModel.id == ticket_id
    ).first()

    # Handle missing ticket
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    try:
        result = classify_ticket(
            title=ticket.title,
            description=ticket.description
        )

        return result.model_dump()

    except ClassificationError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )

# POST: Answer a question using the company knowledge base
@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    try:
        result = answer_question(request.question)
        return result

    except AskError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )
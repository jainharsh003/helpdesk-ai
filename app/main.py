from datetime import datetime, timezone
from typing import Literal
from fastapi import FastAPI, HTTPException,status
from pydantic import BaseModel

#Create FastApi Application
app=FastAPI(
    title="Helpdesk AI API",
    description="Rest API for managing helpdesk support tickets.",
    version="1.0.0"

)
#Allowed ticket Statuses
TicketStatus=Literal["open","in_progress","closed"]

#Model for incoming ticket data
class TicketCreate(BaseModel):
    title:str
    description:str
    status:TicketStatus="open"


# Complete ticket model
class Ticket(BaseModel):
    id: int
    title: str
    description: str
    status: TicketStatus
    created_at: datetime


#Temporary in-memory ticket storage
tickets:list[Ticket]=[]


#Post:Create a Ticket Now
@app.post(
    "/tickets",
    response_model=Ticket,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(ticket_data: TicketCreate):

    new_id = max(
        (ticket.id for ticket in tickets),
        default=0
    ) + 1

    new_ticket = Ticket(
        id=new_id,
        title=ticket_data.title,
        description=ticket_data.description,
        status=ticket_data.status,
        created_at=datetime.now(timezone.utc)
    )

    tickets.append(new_ticket)

    return new_ticket


# GET: List all tickets
@app.get("/tickets", response_model=list[Ticket])
def get_all_tickets():
    return tickets



# GET: Get a ticket by ID
@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: int):

    for ticket in tickets:
        if ticket.id == ticket_id:
            return ticket

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Ticket not found"
    )

# DELETE: Delete a ticket by ID
@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int):

    for index, ticket in enumerate(tickets):
        if ticket.id == ticket_id:
            tickets.pop(index)
            return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Ticket not found"
    )
    



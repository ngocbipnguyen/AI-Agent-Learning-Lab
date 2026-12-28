from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..dependencies_common import get_db
from ...repositories.models import Ticket
from ..schemas.chat import TicketResponse

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: str, db: Session = Depends(get_db)):

    ticket = (
        db.query(Ticket)
        .filter(Ticket.ticket_id == ticket_id)
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "ticket_id": ticket.ticket_id,
        "department": ticket.department,
        "email": ticket.email,
        "owner_email": ticket.owner_email,
        "customer_id": ticket.customer_id,
        "status": ticket.status,
        "priority": ticket.priority
    }
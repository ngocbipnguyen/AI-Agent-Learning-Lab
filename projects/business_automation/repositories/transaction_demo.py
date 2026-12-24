from ..database import SessionLocal
from .models import Ticket
from .ticket_repository import get_or_create_customer


def create_ticket_transaction(ticket: dict):

    with SessionLocal() as db:

        try:
            customer = get_or_create_customer(db, ticket["owner_email"])

            new_ticket = Ticket(
                ticket_id=ticket["ticket_id"],
                department=ticket["department"],
                email=ticket["email"],
                owner_email=ticket["owner_email"],
                status="pending",
                priority="normal",
                customer_id=customer.customer_id
            )

            db.add(new_ticket)

            # Thao tác thứ hai
            new_ticket.status = "processing"

            db.commit()

            return "Transaction completed successfully"

        except Exception:
            db.rollback()
            raise
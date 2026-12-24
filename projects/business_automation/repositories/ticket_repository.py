import uuid

from ..database import SessionLocal
from .models import Customer, Ticket

def save_ticket(ticket: dict):

    with SessionLocal() as db:

        try:
            customer = get_or_create_customer(db, ticket["owner_email"])
            db_ticket = (
                db.query(Ticket)
                .filter(Ticket.ticket_id == ticket["ticket_id"])
                .first()
            )

            if db_ticket is None:
                db_ticket = Ticket(
                    ticket_id=ticket["ticket_id"],
                    department=ticket["department"],
                    email=ticket["email"],
                    owner_email=ticket["owner_email"],
                    status=ticket["status"],
                    priority=ticket.get("priority", "normal"),
                    customer_id=customer.customer_id
                )

                db.add(db_ticket)

            else:
                db_ticket.department = ticket["department"]
                db_ticket.email = ticket["email"]
                db_ticket.owner_email = ticket["owner_email"]
                db_ticket.customer_id = customer.customer_id
                db_ticket.status = ticket["status"]

                if "priority" in ticket:
                    db_ticket.priority = ticket["priority"]

            db.commit()
            db.refresh(db_ticket)

            return {
                "ticket_id": db_ticket.ticket_id,
                "department": db_ticket.department,
                "email": db_ticket.email,
                "owner_email": db_ticket.owner_email,
                "customer_id": db_ticket.customer_id,
                "status": db_ticket.status,
                "priority": db_ticket.priority
            }

        except Exception:
            db.rollback()
            raise


def get_ticket(ticket_id: str):

    with SessionLocal() as db:

        ticket = (
            db.query(Ticket)
            .filter(Ticket.ticket_id == ticket_id)
            .first()
        )

        if ticket is None:
            return None

        return {
            "ticket_id": ticket.ticket_id,
            "department": ticket.department,
            "email": ticket.email,
            "owner_email": ticket.owner_email,
            "customer_id": ticket.customer_id,
            "status": ticket.status,
            "priority": ticket.priority
        }


def get_or_create_customer(db, owner_email: str):

    customer = (
        db.query(Customer)
        .filter(Customer.email == owner_email)
        .first()
    )

    if customer is None:
        customer = Customer(
            customer_id=str(uuid.uuid4()),
            email=owner_email
        )
        db.add(customer)
        db.flush()

    return customer
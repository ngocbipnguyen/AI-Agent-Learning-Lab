from projects.business_automation.database import Base, engine
from projects.business_automation.repositories.models import Ticket
from projects.business_automation.repositories.ticket_repository import (
    save_ticket,
    get_ticket
)


def test_save_and_get_ticket():

    Base.metadata.create_all(bind=engine)

    ticket = {
        "ticket_id": "SUP-TEST-001",
        "department": "support",
        "email": "Test customer",
        "owner_email": "test@example.com",
        "status": "created",
        "priority": "normal"
    }

    saved_ticket = save_ticket(ticket)

    assert saved_ticket["priority"] == "normal"

    ticket["customer_id"] = saved_ticket["customer_id"]


    result = get_ticket("SUP-TEST-001")

    assert result == ticket



def test_get_ticket_not_found():

    Base.metadata.create_all(bind=engine)

    result = get_ticket("SUP-NOT-EXIST")

    assert result is None

def test_save_ticket_replace_existing():

    Base.metadata.create_all(bind=engine)

    ticket = {
        "ticket_id": "SUP-TEST-002",
        "department": "support",
        "email": "Old content",
        "owner_email": "test@example.com",
        "status": "created",
        "priority": "high"
    }

    save_ticket(ticket)

    updated_ticket = ticket.copy()
    updated_ticket["email"] = "New content"

    save_ticket(updated_ticket)

    result = get_ticket("SUP-TEST-002")

    assert result["email"] == "New content"
    assert result["priority"] == "high"
    updated_ticket["priority"] = "low"

    save_ticket(updated_ticket)

    result = get_ticket("SUP-TEST-002")

    assert result["priority"] == "low"
from repositories.ticket_repository import (
    init_db,
    save_ticket,
    get_ticket
)


def test_save_and_get_ticket():

    init_db()

    ticket = {
        "ticket_id": "SUP-TEST-001",
        "department": "support",
        "email": "Test customer",
        "owner_email": "test@example.com",
        "status": "created"
    }

    save_ticket(ticket)

    result = get_ticket("SUP-TEST-001")

    assert result == ticket



def test_get_ticket_not_found():

    init_db()

    result = get_ticket("SUP-NOT-EXIST")

    assert result is None

def test_save_ticket_replace_existing():

    init_db()

    ticket = {
        "ticket_id": "SUP-TEST-002",
        "department": "support",
        "email": "Old content",
        "owner_email": "test@example.com",
        "status": "created"
    }

    save_ticket(ticket)

    updated_ticket = ticket.copy()
    updated_ticket["email"] = "New content"

    save_ticket(updated_ticket)

    result = get_ticket("SUP-TEST-002")

    assert result["email"] == "New content"
# # Database mô phỏng lưu Support Tickets
# tickets_db = {}


# def save_ticket(ticket: dict):
#     tickets_db[ticket["ticket_id"]] = ticket

#     return ticket


# def get_ticket(ticket_id: str):
#     ticket = tickets_db.get(ticket_id)

#     return ticket

import sqlite3

from pathlib import Path
from ..database import SessionLocal
from .models import Ticket

DB_PATH = Path(__file__).resolve().parents[1] / "tickets.db"

def save_ticket(ticket: dict):

    db = SessionLocal()

    try:
        # Tìm ticket đã tồn tại theo ticket_id
        db_ticket = (
            db.query(Ticket)
            .filter(Ticket.ticket_id == ticket["ticket_id"])
            .first()
        )

        if db_ticket is None:
            # Chưa tồn tại thì tạo mới
            db_ticket = Ticket(
                ticket_id=ticket["ticket_id"],
                department=ticket["department"],
                email=ticket["email"],
                owner_email=ticket["owner_email"],
                status=ticket["status"],
                priority=ticket.get("priority", "normal")
            )

            db.add(db_ticket)

        else:
            db_ticket.department = ticket["department"]
            db_ticket.email = ticket["email"]
            db_ticket.owner_email = ticket["owner_email"]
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
            "status": db_ticket.status,
            "priority": db_ticket.priority
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_ticket(ticket_id: str):

    db = SessionLocal()

    try:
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
            "status": ticket.status,
            "priority": ticket.priority
        }

    finally:
        db.close()
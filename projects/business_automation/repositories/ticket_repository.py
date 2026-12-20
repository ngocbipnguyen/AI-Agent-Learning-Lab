# # Database mô phỏng lưu Support Tickets
# tickets_db = {}


# def save_ticket(ticket: dict):
#     tickets_db[ticket["ticket_id"]] = ticket

#     return ticket


# def get_ticket(ticket_id: str):
#     ticket = tickets_db.get(ticket_id)

#     return ticket

import sqlite3

DB_PATH = "projects/business_automation/tickets.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            department TEXT NOT NULL,
            email TEXT NOT NULL,
            owner_email TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def save_ticket(ticket: dict):
    conn = get_connection()

    conn.execute("""
        INSERT OR REPLACE INTO tickets
        (ticket_id, department, email, owner_email, status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        ticket["ticket_id"],
        ticket["department"],
        ticket["email"],
        ticket["owner_email"],
        ticket["status"]
    ))

    conn.commit()
    conn.close()

    return ticket

def get_ticket(ticket_id: str):
    conn = get_connection()

    cursor = conn.execute("""
        SELECT ticket_id, department, email, owner_email, status
        FROM tickets
        WHERE ticket_id = ?
    """, (ticket_id,))

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return None

    return {
        "ticket_id": row[0],
        "department": row[1],
        "email": row[2],
        "owner_email": row[3],
        "status": row[4]
    }
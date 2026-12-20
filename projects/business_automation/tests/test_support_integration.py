import json

from repositories.ticket_repository import init_db, get_ticket
from tools.support import create_support_ticket, draft_support_reply


def test_create_ticket_and_draft_reply():

    init_db()

    # Bước 1: Tạo Support Ticket
    create_support_ticket(
        email="Customer needs order support",
        owner_email="customer@example.com"
    )

    # Bước 2: Kiểm tra Ticket đã được lưu vào SQLite
    ticket = get_ticket("SUP-001")

    assert ticket is not None
    assert ticket["owner_email"] == "customer@example.com"

    # Bước 3: Tạo bản nháp phản hồi
    result = draft_support_reply(
        ticket_id="SUP-001",
        user_email="customer@example.com"
    )

    result = json.loads(result)

    assert result["status"] == "drafted"
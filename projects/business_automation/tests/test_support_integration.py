
import json

from projects.business_automation.agent.context import AgentContext
from projects.business_automation.database import Base, engine
from projects.business_automation.repositories.ticket_repository import get_ticket
from projects.business_automation.tools.support import (
    create_support_ticket,
    draft_support_reply
)


def test_create_ticket_and_draft_reply():

    Base.metadata.create_all(bind=engine)

    context = AgentContext(
        authenticated_user_email="customer@example.com"
    )

    # Bước 1: Tạo Support Ticket
    result = create_support_ticket(
        email="Customer needs order support",
        context=context
    )

    ticket = json.loads(result)
    ticket_id = ticket["ticket_id"]

    # Bước 2: Kiểm tra Ticket đã được lưu vào SQLite
    saved_ticket = get_ticket(ticket_id)

    assert saved_ticket is not None
    assert saved_ticket["owner_email"] == "customer@example.com"

    # Bước 3: Tạo bản nháp phản hồi
    result = draft_support_reply(
        ticket_id=ticket_id,
        context=context
    )

    result = json.loads(result)

    assert result["status"] == "drafted"

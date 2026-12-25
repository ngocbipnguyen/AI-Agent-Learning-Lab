import uuid
from ..repositories.ticket_repository import save_ticket, get_ticket


def create_support_ticket(email: str, owner_email: str):
    ticket = {
        "ticket_id": f"SUP-{uuid.uuid4().hex[:8].upper()}",
        "department": "support",
        "email": email,
        "owner_email": owner_email,
        "status": "created",
        "priority": "normal"
    }

    saved_ticket = save_ticket(ticket)

    return saved_ticket


def check_ticket_access(ticket_id: str, user_email: str):
    ticket = get_ticket(ticket_id)

    if ticket is None:
        return False

    if ticket["owner_email"] != user_email:
        return False

    return True


def draft_support_reply(ticket_id: str, user_email: str):
    if not check_ticket_access(ticket_id, user_email):
        raise PermissionError(
            "Bạn không có quyền truy cập Support Ticket này."
        )

    return {
        "ticket_id": ticket_id,
        "subject": f"Phản hồi yêu cầu hỗ trợ {ticket_id}",
        "body": (
            "Chúng tôi rất xin lỗi vì đơn hàng của bạn bị giao chậm. "
            "Bộ phận hỗ trợ đã tiếp nhận yêu cầu và sẽ kiểm tra "
            "để sớm cập nhật tình trạng đơn hàng."
        ),
        "status": "drafted"
    }
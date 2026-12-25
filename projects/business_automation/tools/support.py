import json

from ..services.support_service import (
    create_support_ticket as service_create_support_ticket,
    check_ticket_access as service_check_ticket_access,
    draft_support_reply as service_draft_support_reply
)


def create_support_ticket(email: str, context):
    ticket = service_create_support_ticket(
        email,
        context.authenticated_user_email
    )

    print("\n[TOOL EXECUTION]")
    print("Support ticket created!")

    return json.dumps(ticket, ensure_ascii=False)


def check_ticket_access(ticket_id: str, user_email: str):
    return service_check_ticket_access(ticket_id, user_email)


def draft_support_reply(ticket_id: str, context):
    draft = service_draft_support_reply(
        ticket_id,
        context.authenticated_user_email
    )

    print("\n[TOOL EXECUTION]")
    print("Support reply drafted!")

    return json.dumps(draft, ensure_ascii=False)
import re


def validate_tool_arguments(tool_name: str, arguments: dict):
    """Kiểm tra arguments trước khi thực thi Tool."""

    allowed_arguments = {
        "create_support_ticket": {"email"},
        "forward_to_sales": {"email"},
        "draft_support_reply": {"ticket_id"},
        "send_email": {"to", "subject", "body"},
        "slow_tool": set()
    }

    expected_keys = allowed_arguments.get(tool_name)

    if expected_keys is None:
        raise ValueError(f"Tool không được phép: {tool_name}")

    if set(arguments.keys()) != expected_keys:
        raise ValueError(
            f"Arguments không hợp lệ cho Tool: {tool_name}"
        )

    if tool_name in ["create_support_ticket", "forward_to_sales"]:

        email = arguments.get("email")

        if not isinstance(email, str) or not email.strip():
            raise ValueError("Nội dung email không hợp lệ.")

        if len(email) > 5000:
            raise ValueError("Nội dung email vượt quá giới hạn 5000 ký tự.")

    elif tool_name == "draft_support_reply":

        ticket_id = arguments.get("ticket_id")

        if not isinstance(ticket_id, str) or not ticket_id.strip():
            raise ValueError("Ticket ID không hợp lệ.")

        ticket_id = ticket_id.strip()

        if not re.fullmatch(r"SUP-[A-F0-9]{8}", ticket_id):
            raise ValueError("Ticket ID sai định dạng.")

    elif tool_name == "send_email":

        to = arguments.get("to")
        subject = arguments.get("subject")
        body = arguments.get("body")

        if not isinstance(to, str) or not to.strip():
            raise ValueError("Email người nhận không hợp lệ.")

        to = to.strip()

        if len(to) > 254:
            raise ValueError("Địa chỉ email quá dài.")

        if not re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            to
        ):
            raise ValueError("Địa chỉ email sai định dạng.")

        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("Subject không hợp lệ.")

        if len(subject) > 200:
            raise ValueError("Subject quá dài.")

        if not isinstance(body, str) or not body.strip():
            raise ValueError("Nội dung email không hợp lệ.")

        if len(body) > 10000:
            raise ValueError("Nội dung email quá dài.")

    elif tool_name == "slow_tool":

        if arguments:
            raise ValueError("slow_tool không nhận arguments.")

    else:
        raise ValueError(f"Tool không được phép: {tool_name}")

    return True
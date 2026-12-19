tools = [
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": "Tạo ticket cho email khiếu nại, lỗi sản phẩm hoặc sự cố giao hàng.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {"type": "string"}
                },
                "required": ["email"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "forward_to_sales",
            "description": "Chuyển email có yêu cầu mua hàng hoặc tư vấn sản phẩm đến Sales.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {"type": "string"}
                },
                "required": ["email"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "draft_support_reply",
            "description": "Soạn email phản hồi khách hàng sau khi Support Ticket đã được tạo. Cần ticket_id từ kết quả của create_support_ticket.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "string"}
                },
                "required": ["ticket_id"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Gửi email cho khách hàng sau khi có sự phê duyệt của con người.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "subject", "body"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]
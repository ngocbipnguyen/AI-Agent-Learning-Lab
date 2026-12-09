
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")


# TOOL 1: Tạo support ticket
def create_support_ticket(email: str):
    raise RuntimeError("Database connection failed!")
    ticket = {
        "ticket_id": "SUP-001",
        "department": "support",
        "email": email,
        "status": "created"
    }

    print("\n[TOOL EXECUTION]")
    print("Support ticket created!")

    return json.dumps(ticket, ensure_ascii=False)


# TOOL 2: Chuyển yêu cầu đến bộ phận bán hàng
def forward_to_sales(email: str):
    result = {
        "department": "sales",
        "email": email,
        "status": "forwarded"
    }

    print("\n[TOOL EXECUTION]")
    print("Email forwarded to Sales!")

    return json.dumps(result, ensure_ascii=False)



# TOOL 3
def draft_support_reply(ticket_id: str):
    draft = {
        "ticket_id": ticket_id,
        "subject": f"Phản hồi yêu cầu hỗ trợ {ticket_id}",
        "body": (
            "Chúng tôi rất xin lỗi vì đơn hàng của bạn bị giao chậm. "
            "Bộ phận hỗ trợ đã tiếp nhận yêu cầu và sẽ kiểm tra "
            "để sớm cập nhật tình trạng đơn hàng."
        ),
        "status": "drafted"
    }

    print("\n[TOOL EXECUTION]")
    print("Support reply drafted!")

    return json.dumps(draft, ensure_ascii=False)


# Khai báo Tools cho LLM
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
    }


    
]


# Tool registry
tool_registry = {
    "create_support_ticket": create_support_ticket,
    "forward_to_sales": forward_to_sales,
    "draft_support_reply": draft_support_reply
}


def validate_tool_arguments(tool_name: str, arguments: dict):
    """Kiểm tra arguments trước khi thực thi Tool."""

    if tool_name in ["create_support_ticket", "forward_to_sales"]:

        email = arguments.get("email")

        if not isinstance(email, str) or not email.strip():
            raise ValueError("Email không hợp lệ.")

    elif tool_name == "draft_support_reply":

        ticket_id = arguments.get("ticket_id")

        if not isinstance(ticket_id, str) or not ticket_id.strip():
            raise ValueError("Ticket ID không hợp lệ.")

    else:
        raise ValueError(f"Tool không được phép: {tool_name}")

    return True




def run_agent(email: str):

    messages = [
        {
            "role": "system",
            "content": """
            
            Bạn là AI Business Automation Agent.

            Nhiệm vụ:
            - Phân tích email khách hàng.
            - Nếu khách hàng khiếu nại, gặp sự cố hoặc báo lỗi:
            1. Gọi create_support_ticket để tạo Support Ticket.
            2. Sau khi nhận được ticket_id từ kết quả Tool,
                gọi draft_support_reply với đúng ticket_id đó.
            3. Sau khi nhận được bản nháp, tổng hợp kết quả
                và thông báo cho người dùng.
            - Nếu khách hàng muốn mua hàng hoặc tư vấn:
            gọi forward_to_sales.
            - Nếu không thuộc hai nhóm trên:
            không gọi Tool, hãy giải thích rằng cần xử lý thủ công.

            Không tự tạo ticket_id.
            Không gọi draft_support_reply trước khi tạo Ticket.
            Không khẳng định hành động đã hoàn thành nếu Tool chưa thực hiện thành công.

            """
        },
        {
            "role": "user",
            "content": email
        }
    ]

    
    # Agent Loop
    MAX_ITERATIONS = 5
    # Giới hạn số lần thử lại Tool
    MAX_RETRIES = 2

    for iteration in range(MAX_ITERATIONS):

        print(f"\n[Agent Loop] Iteration {iteration + 1}/{MAX_ITERATIONS}")

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        assistant_message = response.choices[0].message

        # Nếu LLM không yêu cầu gọi Tool
        if not assistant_message.tool_calls:

            print("\n=== AI BUSINESS AGENT ===")
            print(assistant_message.content)

            break

        # Lưu phản hồi của Assistant có yêu cầu gọi Tool
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Thực thi các Tool được yêu cầu
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            # Validate và kiểm soát dữ liệu đầu vào
            if tool_name in ["create_support_ticket", "forward_to_sales"]:
                arguments["email"] = email

            print(f"\n[AGENT] Selected tool: {tool_name}")
            print(f"[AGENT] Arguments: {arguments}")

            
            tool_function = tool_registry.get(tool_name)

            if not tool_function:
                raise ValueError(f"Unknown tool: {tool_name}")

            
            # Retry Mechanism
            for attempt in range(MAX_RETRIES + 1):

                try:
                    # Validate dữ liệu
                    validate_tool_arguments(tool_name, arguments)

                    print("[AGENT] Arguments validated successfully.")

                    # Thực thi Tool
                    result = tool_function(**arguments)

                    # Tool thành công -> dừng Retry
                    break

                except Exception as e:
                    print(
                        f"[TOOL ERROR] {tool_name} "
                        f"(Attempt {attempt + 1}/{MAX_RETRIES + 1}): {e}"
                    )

                    # Đã hết số lần thử
                    if attempt == MAX_RETRIES:
                        result = json.dumps({
                            "status": "error",
                            "tool": tool_name,
                            "error": str(e)
                        }, ensure_ascii=False)

            # Gửi kết quả thành công hoặc thất bại về LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })



    else:
        print("\n[AGENT] Maximum iterations reached.")



if __name__ == "__main__":

    email = (
        "Đơn hàng của tôi bị giao chậm 5 ngày. "
        "Tôi rất thất vọng và muốn được hỗ trợ giải quyết."
    )

    run_agent(email)



# if __name__ == "__main__":
#     # Test 1: Email hợp lệ
#     validate_tool_arguments(
#         "create_support_ticket",
#         {"email": "customer@example.com"}
#     )
#     print("Test 1: PASSED")

#     # Test 2: Email rỗng
#     try:
#         validate_tool_arguments(
#             "create_support_ticket",
#             {"email": ""}
#         )
#     except ValueError as e:
#         print(f"Test 2: PASSED - {e}")

#     # Test 3: Ticket ID sai kiểu dữ liệu
#     try:
#         validate_tool_arguments(
#             "draft_support_reply",
#             {"ticket_id": 123}
#         )
#     except ValueError as e:
#         print(f"Test 3: PASSED - {e}")

#     # Test 4: Tool không được phép
#     try:
#         validate_tool_arguments(
#             "delete_customer",
#             {}
#         )
#     except ValueError as e:
#         print(f"Test 4: PASSED - {e}")

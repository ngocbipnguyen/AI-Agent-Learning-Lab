
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")


# TOOL 1: Tạo support ticket
def create_support_ticket(email: str):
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
    }
]


# Tool registry
tool_registry = {
    "create_support_ticket": create_support_ticket,
    "forward_to_sales": forward_to_sales
}


def run_agent(email: str):

    messages = [
        {
            "role": "system",
            "content": """
            Bạn là AI Business Automation Agent.

            Nhiệm vụ:
            - Phân tích email khách hàng.
            - Nếu khách hàng khiếu nại, gặp sự cố hoặc báo lỗi:
              gọi create_support_ticket.
            - Nếu khách hàng muốn mua hàng hoặc tư vấn:
              gọi forward_to_sales.
            - Nếu không thuộc hai nhóm trên:
              không gọi Tool, hãy giải thích rằng cần xử lý thủ công.

            Không tự tạo dữ liệu hoặc khẳng định đã thực hiện
            hành động nếu chưa gọi Tool thành công.
            """
        },
        {
            "role": "user",
            "content": email
        }
    ]

    
    # Agent Loop
    MAX_ITERATIONS = 5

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

            print(f"\n[AGENT] Selected tool: {tool_name}")
            print(f"[AGENT] Arguments: {arguments}")

            tool_function = tool_registry.get(tool_name)

            if not tool_function:
                raise ValueError(f"Unknown tool: {tool_name}")

            result = tool_function(**arguments)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    else:
        print("\n[AGENT] Maximum iterations reached.")



if __name__ == "__main__":

    email = (
        "Tôi muốn mua laptop để lập trình AI."
    )

    run_agent(email)

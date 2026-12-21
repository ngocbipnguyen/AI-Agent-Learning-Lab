import asyncio
import inspect
import json
import logging
import time
import uuid

from .prompts import SYSTEM_PROMPT
from .approval import request_human_approval
from .execution import execute_tool_with_timeout
from .client import client

from ..tools.schemas import tools
from ..tools.registry import tool_registry

from ..security.data_masking import mask_sensitive_data
from ..security.prompt_guard import detect_prompt_injection
from ..security.input_validation import validate_tool_arguments
from ..security.rate_limiter import RateLimiter

from ..config.settings import (
    MODEL_NAME,
    ALLOWED_TOOLS,
    MAX_ITERATIONS,
    MAX_RETRIES,
    TOOL_TIMEOUT
)


def run_agent(email: str, authenticated_user_email: str):

    # Kiểm tra Prompt Injection trước khi gửi nội dung cho LLM
    if detect_prompt_injection(email):
        print("[SECURITY] Suspicious prompt injection detected.")

        print(
            "Yêu cầu bị từ chối vì phát hiện nội dung "
            "có dấu hiệu Prompt Injection."
        )

        return
    limiter = RateLimiter(
        max_calls=3,
        time_window=10
    )
    request_id = str(uuid.uuid4())[:8]

    logging.info(
        f"Agent started | request_id={request_id}"
    )
    agent_start_time = time.perf_counter()
    TEST_RATE_LIMIT = False
    if TEST_RATE_LIMIT:
        print("\n=== RATE LIMIT INTEGRATION TEST ===")

        for i in range(4):
            if limiter.allow_request():
                print(f"Tool Call {i + 1}: ALLOWED")
            else:
                print(f"Tool Call {i + 1}: BLOCKED")

        return

    safe_email = mask_sensitive_data(email)
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": safe_email
        }
    ]

    for iteration in range(MAX_ITERATIONS):

        logging.info(
            f"[request_id={request_id}] Agent iteration "
            f"{iteration + 1}/{MAX_ITERATIONS}"
        )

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
            total_time = time.perf_counter() - agent_start_time

            logging.info(
                f"[request_id={request_id}] "
                f"Total execution time: {total_time:.2f}s"
            )
            logging.info(
                f"[request_id={request_id}] Agent completed successfully."
            )
            print(assistant_message.content)

            return assistant_message.content

        # Lưu phản hồi của Assistant có yêu cầu gọi Tool
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Thực thi các Tool được yêu cầu
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            # Kiểm tra Tool có được cấp quyền hay không
            if tool_name not in ALLOWED_TOOLS:
                logging.warning(
                    f"[request_id={request_id}] "
                    f"Unauthorized tool access: {tool_name}"
                )

                result = json.dumps({
                    "status": "error",
                    "error": f"Permission denied for tool: {tool_name}"
                }, ensure_ascii=False)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

                continue


            # Khởi tạo trạng thái phê duyệt
            approved = False
            logging.info(
                f"[request_id={request_id}] Selected tool: {tool_name}"
            )
            arguments = json.loads(tool_call.function.arguments)
            # Validate và kiểm soát dữ liệu đầu vào
            if tool_name in ["create_support_ticket", "forward_to_sales"]:
                arguments["email"] = email

            print(f"\n[AGENT] Selected tool: {tool_name}")
            safe_arguments = mask_sensitive_data(
                json.dumps(arguments, ensure_ascii=False)
            )

            print(f"[AGENT] Arguments: {safe_arguments}")

            
            

            tool_function = tool_registry.get(tool_name)

            if not tool_function:
                raise ValueError(f"Unknown tool: {tool_name}")

            if not limiter.allow_request():
                print("[RATE LIMIT] Too many tool calls.")

                result = json.dumps({
                    "status": "error",
                    "error": "Rate limit exceeded."
                }, ensure_ascii=False)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

                continue
            # Human-in-the-loop: yêu cầu xác nhận trước khi gửi email
            if tool_name == "send_email" and not approved:
                approved = request_human_approval(
                    tool_name,
                    arguments
                )

                if not approved:
                    logging.warning(
                        f"[request_id={request_id}] "
                        "Human rejected send_email."
                    )

                    result = json.dumps({
                        "status": "rejected",
                        "message": "Email sending was rejected by human."
                    }, ensure_ascii=False)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                    continue
            
            for attempt in range(MAX_RETRIES + 1):

                try:
                    start_time = time.perf_counter()

                    # 1. Validate dữ liệu
                    validate_tool_arguments(tool_name, arguments)

                    print("[AGENT] Arguments validated successfully.")

                    # 2. Human-in-the-loop
                    if tool_name == "send_email" and not approved:

                        approved = request_human_approval(
                            tool_name,
                            arguments
                        )

                        if not approved:
                            logging.warning(
                                f"[request_id={request_id}] "
                                "Human rejected send_email."
                            )

                            result = json.dumps({
                                "status": "rejected",
                                "message": "Email sending was rejected by human."
                            }, ensure_ascii=False)

                            break

                    # 3. Execute Tool
                    if inspect.iscoroutinefunction(tool_function):
                        result = asyncio.run(
                            execute_tool_with_timeout(
                                tool_function,
                                arguments,
                                TOOL_TIMEOUT
                            )
                        )
                    else:
                        if tool_name == "create_support_ticket":
                            result = tool_function(
                                **arguments,
                                owner_email=authenticated_user_email
                            )

                        elif tool_name == "draft_support_reply":
                            result = tool_function(
                                **arguments,
                                user_email=authenticated_user_email
                            )

                        else:
                            result = tool_function(**arguments)

                    execution_time = time.perf_counter() - start_time

                    logging.info(
                        f"[request_id={request_id}] "
                        f"Tool {tool_name} completed in {execution_time:.2f}s"
                    )
                    logging.info(
                        f"[request_id={request_id}] "
                        f"Tool {tool_name} executed successfully."
                    )

                    # Tool thành công -> dừng Retry
                    break

                except ValueError as e:
                    print(f"[VALIDATION ERROR] {tool_name}: {e}")

                    result = json.dumps({
                        "status": "error",
                        "tool": tool_name,
                        "error": str(e)
                    }, ensure_ascii=False)

                    break

                except Exception as e:
                    logging.error(
                        f"[request_id={request_id}] "
                        f"Tool {tool_name} failed "
                        f"(Attempt {attempt + 1}/{MAX_RETRIES + 1}) | "
                        f"error_type={type(e).__name__}"
                    )

                    if attempt == MAX_RETRIES:
                        result = json.dumps({
                            "status": "error",
                            "tool": tool_name,
                            "error": mask_sensitive_data(str(e))
                        }, ensure_ascii=False)

            # Gửi kết quả về LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })




    else:
        print("\n[AGENT] Maximum iterations reached.")



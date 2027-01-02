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

from .context import AgentContext
from .state import AgentState
from .result import AgentResult
import openai
from ..database import SessionLocal
from ..repositories.tool_operation_repository import ToolOperationRepository
import hashlib
from ..config.logging_config import get_context_logger
logger = logging.getLogger(__name__)
def run_agent(
    email: str,
    authenticated_user_email: str,
    user_id: str,
    job_id: str
):

    context = AgentContext(
        authenticated_user_email=authenticated_user_email
    )

    db = SessionLocal()
    operation_repo = ToolOperationRepository(db)

    # Kiểm tra Prompt Injection trước khi gửi nội dung cho LLM
    if detect_prompt_injection(email):
        print("[SECURITY] Suspicious prompt injection detected.")

        print(
            "Yêu cầu bị từ chối vì phát hiện nội dung "
            "có dấu hiệu Prompt Injection."
        )

        return AgentResult(
            request_id=str(uuid.uuid4())[:8],
            status="failed",
            response=None,
            error="Prompt injection detected."
        )
    limiter = RateLimiter(
        max_calls=3,
        time_window=10
    )
    request_id = str(uuid.uuid4())[:8]

    logger = get_context_logger(
        __name__,
        request_id=request_id,
        job_id=job_id
    )

    logger.info("Agent started")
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
    state = AgentState(
        request_id=request_id,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": safe_email}
        ]
    )
    try:
        for state.current_iteration in range(MAX_ITERATIONS):

            logger.info(
                f"Agent iteration {state.current_iteration + 1}/{MAX_ITERATIONS}"
            )

            for attempt in range(MAX_RETRIES + 1):

                try:
                    response = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=state.messages,
                        tools=tools,
                        tool_choice="auto",
                        temperature=0
                    )

                    break

                except openai.APITimeoutError:
                    logger.warning(
                        f"OpenAI timeout | attempt={attempt + 1}"
                    )

                    if attempt == MAX_RETRIES:
                        raise

                except openai.APIConnectionError:
                    logger.warning(
                        f"OpenAI connection error | attempt={attempt + 1}"
                    )

                    if attempt == MAX_RETRIES:
                        raise

                except openai.RateLimitError:
                    logger.warning(
                        f"OpenAI rate limit | attempt={attempt + 1}"
                    )

                    if attempt == MAX_RETRIES:
                        raise

                time.sleep(2 ** attempt)

            assistant_message = response.choices[0].message

            # Nếu LLM không yêu cầu gọi Tool
            if not assistant_message.tool_calls:

                print("\n=== AI BUSINESS AGENT ===")
                total_time = time.perf_counter() - agent_start_time

                logger.info(
                    f"Total execution time: {total_time:.2f}s"
                )
                logger.info(
                     "Agent completed successfully."
                )
                print(assistant_message.content)

                state.status = "completed"
                return AgentResult(
                    request_id=state.request_id,
                    status=state.status,
                    response=assistant_message.content,
                    error=state.error
                )

            # Lưu phản hồi của Assistant có yêu cầu gọi Tool
            state.messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            # Thực thi các Tool được yêu cầu
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                # Kiểm tra Tool có được cấp quyền hay không
                if tool_name not in ALLOWED_TOOLS:
                    logger.warning(
                        f"Unauthorized tool access: {tool_name}"
                    )

                    result = json.dumps({
                        "status": "error",
                        "error": f"Permission denied for tool: {tool_name}"
                    }, ensure_ascii=False)

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                    continue


                # Khởi tạo trạng thái phê duyệt
                approved = False
                logger.info(
                    f"Selected tool: {tool_name}"
                )

                try:
                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except json.JSONDecodeError:
                    logger.exception(
                        f"Invalid JSON arguments from tool {tool_name}."
                    )

                    result = json.dumps({
                        "status": "error",
                        "tool": tool_name,
                        "error": "Invalid tool arguments format."
                    }, ensure_ascii=False)

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                    continue

                # Validate và kiểm soát dữ liệu đầu vào
                if tool_name in ["create_support_ticket", "forward_to_sales"]:
                    arguments["email"] = email

                print(f"\n[AGENT] Selected tool: {tool_name}")
                safe_arguments = mask_sensitive_data(
                    json.dumps(arguments, ensure_ascii=False)
                )

                print(f"[AGENT] Arguments: {safe_arguments}")

                
                

                tool_config = tool_registry.get(tool_name)

                if not tool_config:
                    logger.warning(
                        f"Unknown tool requested: {tool_name}"
                    )

                    result = json.dumps({
                        "status": "error",
                        "tool": tool_name,
                        "error": f"Unknown tool: {tool_name}"
                    }, ensure_ascii=False)

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                    continue
                
                tool_function = tool_config.function
                operation_payload = json.dumps(
                    {
                        "job_id": job_id,
                        "tool": tool_name,
                        "arguments": arguments
                    },
                    sort_keys=True,
                    ensure_ascii=False
                )

                operation_key = hashlib.sha256(
                    operation_payload.encode("utf-8")
                ).hexdigest()



                # Check persisted operation before creating a new one
                previous_operations = operation_repo.get_all_by_operation_key(
                    operation_key
                )

                if any(
                    operation.status in ("running", "unknown")
                    for operation in previous_operations
                ):
                    logger.warning(
                        f"Blocked previously uncertain operation: {tool_name}"
                    )

                    result = json.dumps({
                        "status": "unknown",
                        "tool": tool_name,
                        "error": "Previous operation has not been verified. "
                                "Execution blocked to prevent duplicate side effects."
                    }, ensure_ascii=False)

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                    continue


                operation_id = str(uuid.uuid4())
                operation_repo.create(
                    operation_id=operation_id,
                    operation_key=operation_key,
                    job_id=job_id,
                    tool_name=tool_name
                )

                if operation_key in state.uncertain_operations:
                    operation_repo.update_status(
                        operation_id=operation_id,
                        status="unknown",
                        error="Previously timed-out operation. Verification required."
                    )
                    logger.warning(
                        f"Blocked uncertain operation: {tool_name}"
                    )

                    result = json.dumps({
                        "status": "unknown",
                        "tool": tool_name,
                        "error": "This operation previously timed out. "
                                "Please verify its execution status before retrying."
                    }, ensure_ascii=False)

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                    continue
                                
                if not limiter.allow_request(user_id):
                    operation_repo.update_status(
                        operation_id=operation_id,
                        status="failed",
                        error="Rate limit exceeded."
                    )
                    print("[RATE LIMIT] Too many tool calls.")

                    result = json.dumps({
                        "status": "error",
                        "error": "Rate limit exceeded."
                    }, ensure_ascii=False)

                    state.messages.append({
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
                        logger.warning(
                            "Human rejected send_email."
                        )

                        operation_repo.update_status(
                            operation_id=operation_id,
                            status="failed",
                            error="Human approval rejected."
                        )

                        result = json.dumps({
                            "status": "rejected",
                            "message": "Email sending was rejected by human."
                        }, ensure_ascii=False)

                        state.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result
                        })

                        continue
                
                # operation_id = str(uuid.uuid4())

                # operation_repo.create(
                #     operation_id=operation_id,
                #     operation_key=operation_key,
                #     job_id=job_id,
                #     tool_name=tool_name
                # )
                max_retries = tool_config.max_retries if tool_config.retryable else 0

                # Count one logical tool execution, regardless of retries.
                state.total_tool_executions += 1

                for attempt in range(max_retries + 1):

                    # Count additional attempts as retries.
                    if attempt > 0:
                        state.total_tool_retries += 1

                    try:
                        start_time = time.perf_counter()

                        # 1. Validate dữ liệu
                        validate_tool_arguments(tool_name, arguments)

                        print("[AGENT] Arguments validated successfully.")

                        # 2. Human-in-the-loop
                        # if tool_name == "send_email" and not approved:

                        #     approved = request_human_approval(
                        #         tool_name,
                        #         arguments
                        #     )

                        #     if not approved:
                        #         logger.warning(
                        #             "Human rejected send_email."
                        #         )

                        #         result = json.dumps({
                        #             "status": "rejected",
                        #             "message": "Email sending was rejected by human."
                        #         }, ensure_ascii=False)

                        #         break

                        # 3. Execute Tool
                        if inspect.iscoroutinefunction(tool_function):
                            result = asyncio.run(
                                execute_tool_with_timeout(
                                    tool_function,
                                    arguments,
                                    tool_config.timeout
                                )
                            )
                        else:
                            if "context" in inspect.signature(tool_function).parameters:
                                result = tool_function(
                                    **arguments,
                                    context=context
                                )
                            else:
                                result = tool_function(**arguments)

                        execution_time = time.perf_counter() - start_time

                        state.total_tool_execution_time += execution_time
                        state.successful_tool_executions += 1

                        logger.info(
                            f"Tool {tool_name} completed in {execution_time:.2f}s"
                        )
                        logger.info(
                            f"Tool {tool_name} executed successfully."
                        )

                        operation_repo.update_status(
                            operation_id=operation_id,
                            status="completed",
                            result=result
                        )

                        # Tool thành công -> dừng Retry
                        break

                    except ValueError as e:
                        state.failed_tool_executions += 1
                        logger.warning(
                            f"Tool {tool_name} validation failed: {e}"
                        )

                        operation_repo.update_status(
                            operation_id=operation_id,
                            status="failed",
                            error=mask_sensitive_data(str(e))
                        )

                        result = json.dumps({
                            "status": "error",
                            "tool": tool_name,
                            "error": str(e)
                        }, ensure_ascii=False)

                        break

                    except TimeoutError:
                        logger.warning(
                            f"Tool {tool_name} timed out "
                            f"(Attempt {attempt + 1}/{max_retries + 1})"
                        )

                        if not tool_config.retryable:
                            state.failed_tool_executions += 1
                            state.uncertain_operations.add(operation_key)
                            operation_repo.update_status(
                                operation_id=operation_id,
                                status="unknown",
                                error="Tool execution timed out. Execution status is unknown."
                            )
                            result = json.dumps({
                                "status": "unknown",
                                "tool": tool_name,
                                "error": "Tool execution timed out. Execution status is unknown."
                            }, ensure_ascii=False)
                            break

                        if attempt == max_retries:
                            state.failed_tool_executions += 1
                            operation_repo.update_status(
                                operation_id=operation_id,
                                status="unknown",
                                error="Tool execution timed out after maximum retries. Execution status requires verification."
                            )

                            state.uncertain_operations.add(operation_key)

                            result = json.dumps({
                                "status": "unknown",
                                "tool": tool_name,
                                "error": "Tool execution timed out after maximum retries."
                            }, ensure_ascii=False)
                            break

                        continue

                    except Exception as e:
                        state.failed_tool_executions += 1
                        logger.exception(
                            f"Tool {tool_name} failed permanently | "
                            f"error_type={type(e).__name__}"
                        )

                        operation_repo.update_status(
                            operation_id=operation_id,
                            status="unknown",
                            error=mask_sensitive_data(
                                f"Tool execution raised an exception. "
                                f"External side effect may have occurred: {str(e)}"
                            )
                        )
                        state.uncertain_operations.add(operation_key)


                        result = json.dumps({
                            "status": "error",
                            "tool": tool_name,
                            "error": mask_sensitive_data(str(e))
                        }, ensure_ascii=False)

                        break

                # Gửi kết quả về LLM
                state.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })




        else:
            state.status = "failed"
            state.error = "Maximum iterations reached."

            print("\n[AGENT] Maximum iterations reached.")

            return AgentResult(
                request_id=state.request_id,
                status=state.status,
                response=None,
                error=state.error
            )
    except Exception as e:
        state.status = "failed"
        state.error = mask_sensitive_data(str(e))

        logger.exception(
            "Unexpected agent error."
        )

        return AgentResult(
            request_id=state.request_id,
            status=state.status,
            response=None,
            error=state.error
        )

    finally:
        logger.info(
            "Agent Metrics | "
            f"total_executions={state.total_tool_executions} | "
            f"successful={state.successful_tool_executions} | "
            f"failed={state.failed_tool_executions} | "
            f"retries={state.total_tool_retries} | "
            f"total_execution_time={state.total_tool_execution_time:.2f}s | "
            f"average_execution_time={state.average_tool_execution_time:.2f}s"
        )

        db.close()



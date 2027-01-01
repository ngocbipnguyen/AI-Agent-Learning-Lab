from .support import (
    create_support_ticket,
    draft_support_reply
)

from .sales import forward_to_sales
from .email import send_email
from .slow import slow_tool
from dataclasses import dataclass
from typing import Callable



@dataclass
class ToolConfig:
    function: Callable
    retryable: bool = False
    max_retries: int = 0
    timeout: int = 3



tool_registry = {
    "create_support_ticket": ToolConfig(
        function=create_support_ticket,
        retryable=False,
        max_retries=0,
        timeout=3
    ),

    "forward_to_sales": ToolConfig(
        function=forward_to_sales,
        retryable=False,
        max_retries=0,
        timeout=3
    ),

    "draft_support_reply": ToolConfig(
        function=draft_support_reply,
        retryable=True,
        max_retries=2,
        timeout=3
    ),

    "send_email": ToolConfig(
        function=send_email,
        retryable=False,
        max_retries=0,
        timeout=3
    ),

    "slow_tool": ToolConfig(
        function=slow_tool,
        retryable=False,
        max_retries=0,
        timeout=3
    )
}
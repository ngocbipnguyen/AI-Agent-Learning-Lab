from tools.support import (
    create_support_ticket,
    draft_support_reply
)

from tools.sales import forward_to_sales
from tools.email import send_email
from tools.slow import slow_tool

tool_registry = {
    "create_support_ticket": create_support_ticket,
    "forward_to_sales": forward_to_sales,
    "draft_support_reply": draft_support_reply,
    "send_email": send_email,
    "slow_tool": slow_tool
}
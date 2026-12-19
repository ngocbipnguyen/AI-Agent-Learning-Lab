import os
from dotenv import load_dotenv

load_dotenv(override=True)

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

ALLOWED_TOOLS = {
    "create_support_ticket",
    "forward_to_sales",
    "draft_support_reply",
    "send_email",
}

MAX_ITERATIONS = 5

MAX_RETRIES = 2

TOOL_TIMEOUT = 3
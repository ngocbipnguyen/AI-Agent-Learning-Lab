import os
from dotenv import load_dotenv

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
if ENVIRONMENT not in {"development", "testing", "production"}:
    raise ValueError(
        f"Invalid ENVIRONMENT: {ENVIRONMENT}"
    )
DEBUG = ENVIRONMENT == "development"


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not configured.")

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

ALLOWED_TOOLS = {
    "create_support_ticket",
    "forward_to_sales",
    "draft_support_reply",
    "send_email",
}

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))

TOOL_TIMEOUT = int(os.getenv("TOOL_TIMEOUT", "3"))
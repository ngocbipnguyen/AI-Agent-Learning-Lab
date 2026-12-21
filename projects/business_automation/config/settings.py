import os
from dotenv import load_dotenv

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

print("ENV FILE EXISTS:", ENV_PATH.exists())
print("API KEY LOADED:", bool(OPENAI_API_KEY))
print("API KEY PREFIX:", OPENAI_API_KEY[:7] if OPENAI_API_KEY else None)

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
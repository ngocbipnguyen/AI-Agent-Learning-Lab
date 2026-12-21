from fastapi import FastAPI

from .routers.chat import router as chat_router
from ..repositories.ticket_repository import init_db

init_db()

app = FastAPI(
    title="AI Business Agent API",
    description="API for AI-powered business automation",
    version="1.0.0"
)


app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "AI Business Agent API is running!"
    }
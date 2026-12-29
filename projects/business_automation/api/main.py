from fastapi import FastAPI

from .routers.chat import router as chat_router
from ..database import Base, engine
from ..repositories.models import Ticket
from .routers.tickets import router as tickets_router
from ..config.settings import DEBUG
from .routers.auth import router as auth_router
from ..config.logging_config import setup_logging

Base.metadata.create_all(bind=engine)
setup_logging()

app = FastAPI(
    title="AI Business Agent API",
    description="API for AI-powered business automation",
    version="1.0.0",
    debug=DEBUG
)


app.include_router(chat_router)
app.include_router(tickets_router)
app.include_router(auth_router)

@app.get("/")
def home():
    return {
        "message": "AI Business Agent API is running!"
    }
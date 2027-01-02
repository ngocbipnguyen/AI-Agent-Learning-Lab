from fastapi import FastAPI

from .routers.chat import router as chat_router
from ..database import Base, engine
from ..database import SessionLocal
from ..repositories.tool_operation_repository import ToolOperationRepository
from ..repositories.models import Ticket
from .routers.tickets import router as tickets_router
from ..config.settings import DEBUG
from .routers.auth import router as auth_router
from ..config.logging_config import setup_logging
from contextlib import asynccontextmanager
import logging
from .routers.metrics import router as metrics_router
from ..services.job_service import (
    get_stale_jobs,
    update_job
)
Base.metadata.create_all(bind=engine)
setup_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Recover stale jobs
    stale_jobs = get_stale_jobs(stale_after_minutes=10)

    for job in stale_jobs:
        update_job(
            job.job_id,
            status="failed",
            error="Job interrupted by server restart"
        )

        logger.warning(
            f"Recovered stale job: {job.job_id}"
        )

    # 2. Recover interrupted tool operations
    db = SessionLocal()

    try:
        operation_repo = ToolOperationRepository(db)

        running_operations = operation_repo.get_running_operations()

        for operation in running_operations:
            operation_repo.update_status(
                operation_id=operation.operation_id,
                status="unknown",
                error="Operation interrupted by server restart. "
                      "External side effect may have occurred."
            )

            logger.warning(
                f"Recovered interrupted operation: "
                f"{operation.operation_id}, "
                f"tool={operation.tool_name}"
            )

    finally:
        db.close()

    yield


app = FastAPI(
    title="AI Business Agent API",
    description="API for AI-powered business automation",
    version="1.0.0",
    debug=DEBUG,
    lifespan=lifespan
)


app.include_router(chat_router)
app.include_router(tickets_router)
app.include_router(auth_router)
app.include_router(metrics_router)

@app.get("/")
def home():
    return {
        "message": "AI Business Agent API is running!"
    }
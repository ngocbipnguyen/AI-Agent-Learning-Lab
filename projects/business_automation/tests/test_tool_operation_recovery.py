import asyncio
import uuid

from projects.business_automation.api import main as api_main
from projects.business_automation.database import SessionLocal
from projects.business_automation.repositories.job_repository import create_job
from projects.business_automation.repositories.models import ToolOperation


def test_lifespan_recovers_running_operations(monkeypatch):

    job_id = str(uuid.uuid4())
    running_id = str(uuid.uuid4())
    completed_id = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        running_operation = ToolOperation(
            operation_id=running_id,
            operation_key=f"EMAIL-{running_id}",
            job_id=job_id,
            tool_name="send_email",
            status="running"
        )

        completed_operation = ToolOperation(
            operation_id=completed_id,
            operation_key=f"EMAIL-{completed_id}",
            job_id=job_id,
            tool_name="draft_support_reply",
            status="completed"
        )

        db.add_all([running_operation, completed_operation])
        db.commit()

    finally:
        db.close()

    monkeypatch.setattr(
        api_main,
        "get_stale_jobs",
        lambda stale_after_minutes: []
    )

    async def run_lifespan():
        async with api_main.lifespan(api_main.app):
            pass

    asyncio.run(run_lifespan())

    db = SessionLocal()

    try:
        running = db.query(ToolOperation).filter_by(
            operation_id=running_id
        ).first()

        completed = db.query(ToolOperation).filter_by(
            operation_id=completed_id
        ).first()

        assert running.status == "unknown"
        assert completed.status == "completed"

    finally:
        db.query(ToolOperation).filter(
            ToolOperation.operation_id.in_(
                [running_id, completed_id]
            )
        ).delete(synchronize_session=False)

        db.commit()
        db.close()
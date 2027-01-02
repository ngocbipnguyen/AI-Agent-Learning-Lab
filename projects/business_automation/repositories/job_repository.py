from datetime import datetime, timedelta, timezone

from ..database import SessionLocal
from .models import Job
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func, case


def get_job_metrics():
    with SessionLocal() as db:
        metrics = (
            db.query(
                func.count(Job.job_id).label("total_jobs"),

                func.sum(
                    case(
                        (Job.status == "completed", 1),
                        else_=0
                    )
                ).label("successful_jobs"),

                func.sum(
                    case(
                        (Job.status == "failed", 1),
                        else_=0
                    )
                ).label("failed_jobs"),

                func.sum(
                    case(
                        (Job.status == "processing", 1),
                        else_=0
                    )
                ).label("processing_jobs")
            )
            .one()
        )

        duration_records = (
            db.query(
                Job.started_at,
                Job.finished_at
            )
            .filter(
                Job.status.in_(["completed", "failed"]),
                Job.started_at.isnot(None),
                Job.finished_at.isnot(None)
            )
            .all()
        )

        durations = [
            (finished_at - started_at).total_seconds()
            for started_at, finished_at in duration_records
            if finished_at >= started_at
        ]

        completed_jobs = (
            (metrics.successful_jobs or 0)
            + (metrics.failed_jobs or 0)
        )

        success_rate = (
            (metrics.successful_jobs or 0) / completed_jobs * 100
            if completed_jobs > 0
            else 0
        )

        failure_rate = (
            (metrics.failed_jobs or 0) / completed_jobs * 100
            if completed_jobs > 0
            else 0
        )
        average_job_duration = (
            sum(durations) / len(durations)
            if durations else 0
        )

        min_job_duration = min(durations) if durations else 0

        max_job_duration = max(durations) if durations else 0

        return {
            "total_jobs": metrics.total_jobs or 0,
            "successful_jobs": metrics.successful_jobs or 0,
            "failed_jobs": metrics.failed_jobs or 0,
            "processing_jobs": metrics.processing_jobs or 0,
            "success_rate": round(success_rate, 2),
            "failure_rate": round(failure_rate, 2),
            "average_job_duration": round(average_job_duration, 2),
            "min_job_duration": round(min_job_duration, 2),
            "max_job_duration": round(max_job_duration, 2)
        }

def create_job(
    job_id: str,
    owner_user_id: str = None,
    idempotency_key: str = None,
    request_hash: str = None
):
    with SessionLocal() as db:
        try:
            job = Job(
                job_id=job_id,
                owner_user_id=owner_user_id,
                idempotency_key=idempotency_key,
                request_hash=request_hash,
                status="pending"
            )

            db.add(job)
            db.commit()
            db.refresh(job)

            return job

        except IntegrityError:
            db.rollback()
            raise


def get_job(job_id: str):
    with SessionLocal() as db:
        return (
            db.query(Job)
            .filter(Job.job_id == job_id)
            .first()
        )


def update_job(job_id: str, **kwargs):
    with SessionLocal() as db:
        job = (
            db.query(Job)
            .filter(Job.job_id == job_id)
            .first()
        )

        if job is None:
            return None

        for key, value in kwargs.items():
            setattr(job, key, value)

        db.commit()
        db.refresh(job)

        return job

def get_job_by_idempotency_key(idempotency_key: str):
    with SessionLocal() as db:
        return (
            db.query(Job)
            .filter(Job.idempotency_key == idempotency_key)
            .first()
        )


def get_job_by_owner(job_id: str, owner_user_id: str):
    with SessionLocal() as db:
        return (
            db.query(Job)
            .filter(
                Job.job_id == job_id,
                Job.owner_user_id == owner_user_id
            )
            .first()
        )
    
def get_stale_jobs(stale_after_minutes: int = 10):
    cutoff_time = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        - timedelta(minutes=stale_after_minutes)
    )

    with SessionLocal() as db:
        return (
            db.query(Job)
            .filter(
                Job.status == "processing",
                Job.updated_at < cutoff_time
            )
            .all()
        )
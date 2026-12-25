from ..database import SessionLocal
from .models import Job


def create_job(job_id: str):
    with SessionLocal() as db:
        job = Job(
            job_id=job_id,
            status="pending"
        )

        db.add(job)
        db.commit()
        db.refresh(job)

        return job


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
from ..database import SessionLocal
from .models import Job
from sqlalchemy.exc import IntegrityError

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
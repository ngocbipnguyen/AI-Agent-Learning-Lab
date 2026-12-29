import uuid
from sqlalchemy.exc import IntegrityError
from ..repositories.job_repository import (
    create_job as repo_create_job,
    get_job as repo_get_job,
    get_job_by_owner as repo_get_job_by_owner,
    update_job as repo_update_job,
    get_job_by_idempotency_key as repo_get_job_by_idempotency_key,
    get_stale_jobs as repo_get_stale_jobs
)
import hashlib
import json


def get_stale_jobs(stale_after_minutes: int = 10):
    return repo_get_stale_jobs(stale_after_minutes)
    
def generate_request_hash(email: str):
    request_data = {
        "email": email
    }

    normalized_data = json.dumps(
        request_data,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        normalized_data.encode("utf-8")
    ).hexdigest()



def create_job(
    idempotency_key: str = None,
    email: str = None,
    owner_user_id: str = None
):
    request_hash = generate_request_hash(email) if email else None

    if idempotency_key:
        existing_job = repo_get_job_by_idempotency_key(
            idempotency_key
        )

        if existing_job:
            if existing_job.owner_user_id != owner_user_id:
                raise ValueError("Idempotency-Key already used")

            if existing_job.request_hash != request_hash:
                raise ValueError(
                    "Idempotency-Key already used with different request content"
                )

            return existing_job.job_id, False

    job_id = str(uuid.uuid4())

    try:
        repo_create_job(
            job_id,
            owner_user_id=owner_user_id,
            idempotency_key=idempotency_key,
            request_hash=request_hash
        )

        return job_id, True

    except IntegrityError:
        if not idempotency_key:
            raise

        existing_job = repo_get_job_by_idempotency_key(
            idempotency_key
        )

        if existing_job is None:
            raise

        if existing_job.owner_user_id != owner_user_id:
            raise ValueError("Idempotency-Key already used")
        
        if existing_job.request_hash != request_hash:
            raise ValueError(
                "Idempotency-Key already used with different request content"
            )

        return existing_job.job_id, False


def get_job(job_id: str):
    return repo_get_job(job_id)


def update_job(job_id: str, **kwargs):
    return repo_update_job(job_id, **kwargs)

def get_job_by_owner(job_id: str, owner_user_id: str):
    return repo_get_job_by_owner(job_id, owner_user_id)
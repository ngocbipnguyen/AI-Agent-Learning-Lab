import uuid

from ..repositories.job_repository import (
    create_job as repo_create_job,
    get_job as repo_get_job,
    update_job as repo_update_job
)


def create_job():
    job_id = str(uuid.uuid4())

    repo_create_job(job_id)

    return job_id


def get_job(job_id: str):
    return repo_get_job(job_id)


def update_job(job_id: str, **kwargs):
    return repo_update_job(job_id, **kwargs)
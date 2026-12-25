import uuid

from projects.business_automation.repositories.job_repository import (
    create_job,
    get_job,
    update_job
)


def test_create_and_get_job():
    job_id = str(uuid.uuid4())

    created_job = create_job(job_id)

    assert created_job.job_id == job_id
    assert created_job.status == "pending"

    saved_job = get_job(job_id)

    assert saved_job is not None
    assert saved_job.job_id == job_id


def test_update_job():
    job_id = str(uuid.uuid4())

    create_job(job_id)

    updated_job = update_job(
        job_id,
        status="completed",
        result="Agent completed successfully"
    )

    assert updated_job.status == "completed"
    assert updated_job.result == "Agent completed successfully"


def test_get_job_not_found():
    job = get_job(str(uuid.uuid4()))

    assert job is None
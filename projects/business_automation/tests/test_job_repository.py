import uuid
from datetime import datetime, timedelta, timezone
from projects.business_automation.repositories.job_repository import (
    create_job,
    get_job,
    update_job,
    get_job_by_idempotency_key,
    get_job_by_owner,
    get_stale_jobs
)
from fastapi.testclient import TestClient
from projects.business_automation.api.main import app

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

    created_job = create_job(job_id)
    original_updated_at = created_job.updated_at

    updated_job = update_job(
        job_id,
        status="completed",
        result="Agent completed successfully"
    )

    assert updated_job.status == "completed"
    assert updated_job.result == "Agent completed successfully"
    assert updated_job.updated_at >= original_updated_at

def test_get_job_not_found():
    job = get_job(str(uuid.uuid4()))

    assert job is None


def test_create_job_with_idempotency_key():
    job_id = str(uuid.uuid4())
    idempotency_key = f"test-idempotency-{uuid.uuid4()}"

    created_job = create_job(
        job_id,
        idempotency_key=idempotency_key,
        request_hash="hash-abc-123"
    )

    assert created_job.job_id == job_id
    assert created_job.idempotency_key == idempotency_key
    assert created_job.request_hash == "hash-abc-123"

    saved_job = get_job_by_idempotency_key(
        idempotency_key
    )

    assert saved_job is not None
    assert saved_job.job_id == job_id


def test_get_job_by_owner():
    job_id = str(uuid.uuid4())
    owner_user_id = str(uuid.uuid4())

    create_job(
        job_id,
        owner_user_id=owner_user_id
    )

    job = get_job_by_owner(
        job_id,
        owner_user_id
    )

    assert job is not None
    assert job.job_id == job_id
    assert job.owner_user_id == owner_user_id


def test_get_job_by_other_owner():
    job_id = str(uuid.uuid4())
    owner_user_id = str(uuid.uuid4())
    other_user_id = str(uuid.uuid4())

    create_job(
        job_id,
        owner_user_id=owner_user_id
    )

    job = get_job_by_owner(
        job_id,
        other_user_id
    )

    assert job is None


def test_get_stale_jobs():
    stale_job_id = str(uuid.uuid4())
    recent_job_id = str(uuid.uuid4())

    create_job(stale_job_id)
    create_job(recent_job_id)

    update_job(
        stale_job_id,
        status="processing",
        updated_at=(
            datetime.now(timezone.utc).replace(tzinfo=None)
            - timedelta(minutes=15)
        )
    )

    update_job(
        recent_job_id,
        status="processing"
    )

    stale_jobs = get_stale_jobs(stale_after_minutes=10)

    stale_job_ids = [job.job_id for job in stale_jobs]

    assert stale_job_id in stale_job_ids
    assert recent_job_id not in stale_job_ids


def test_lifespan_recovers_stale_jobs():
    job_id = str(uuid.uuid4())

    create_job(job_id)

    update_job(
        job_id,
        status="processing",
        updated_at=(
            datetime.now(timezone.utc).replace(tzinfo=None)
            - timedelta(minutes=15)
        )
    )

    with TestClient(app):
        pass

    recovered_job = get_job(job_id)

    assert recovered_job.status == "failed"
    assert recovered_job.error == "Job interrupted by server restart"
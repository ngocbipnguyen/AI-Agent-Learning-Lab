import pytest
import uuid
from projects.business_automation.services.job_service import (
    create_job,
)

from projects.business_automation.repositories.job_repository import (
    get_job_by_idempotency_key,
)


def test_same_key_same_request_returns_existing_job():
    key = f"test-service-same-{uuid.uuid4()}"
    email = "My order was delivered late. Please help me."

    first_job_id, first_is_new = create_job(
        idempotency_key=key,
        email=email
    )

    second_job_id, second_is_new = create_job(
        idempotency_key=key,
        email=email
    )

    assert first_is_new is True
    assert second_is_new is False
    assert first_job_id == second_job_id


def test_same_key_different_request_raises_error():
    key = f"test-service-different-{uuid.uuid4()}"

    create_job(
        idempotency_key=key,
        email="My order was delivered late."
    )

    with pytest.raises(ValueError):
        create_job(
            idempotency_key=key,
            email="I want to cancel my order."
        )


def test_different_users_cannot_share_idempotency_key():
    key = f"test-cross-user-{uuid.uuid4()}"

    user_a = str(uuid.uuid4())
    user_b = str(uuid.uuid4())

    first_job_id, is_new = create_job(
        idempotency_key=key,
        email="My order was delivered late.",
        owner_user_id=user_a
    )

    assert is_new is True

    with pytest.raises(ValueError, match="Idempotency-Key already used"):
        create_job(
            idempotency_key=key,
            email="My order was delivered late.",
            owner_user_id=user_b
        )

    saved_job = get_job_by_idempotency_key(key)

    assert saved_job is not None
    assert saved_job.job_id == first_job_id
    assert saved_job.owner_user_id == user_a
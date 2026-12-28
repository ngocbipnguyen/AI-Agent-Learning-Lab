import uuid
import bcrypt
import pytest

from projects.business_automation.services.auth_service import (
    hash_password,
    register_user
)


def test_hash_password():
    password = "StrongPassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


def test_register_user():
    email = f"{uuid.uuid4()}@example.com"
    password = "StrongPassword123"

    user = register_user(email, password)

    assert user.email == email
    assert user.password_hash != password
    assert bcrypt.checkpw(
        password.encode("utf-8"),
        user.password_hash.encode("utf-8")
    )


def test_register_duplicate_email():
    email = f"{uuid.uuid4()}@example.com"

    register_user(email, "Password123")

    with pytest.raises(ValueError):
        register_user(email, "AnotherPassword123")
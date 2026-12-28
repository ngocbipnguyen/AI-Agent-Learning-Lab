import uuid
import bcrypt

from ..repositories.user_repository import (
    create_user,
    get_user_by_email
)


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")

    salt = bcrypt.gensalt()

    hashed = bcrypt.hashpw(password_bytes, salt)

    return hashed.decode("utf-8")



def verify_password(
    password: str,
    password_hash: str
) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        password_hash.encode("utf-8")
    )


def authenticate_user(email: str, password: str):
    user = get_user_by_email(email)

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user

def register_user(email: str, password: str):
    existing_user = get_user_by_email(email)

    if existing_user:
        raise ValueError("Email already registered")

    password_hash = hash_password(password)

    user = create_user(
        user_id=str(uuid.uuid4()),
        email=email,
        password_hash=password_hash
    )

    return user
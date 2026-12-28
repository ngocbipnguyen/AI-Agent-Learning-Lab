from ..database import SessionLocal
from .models import User
from sqlalchemy.exc import IntegrityError


def create_user(
    user_id: str,
    email: str,
    password_hash: str
):
    with SessionLocal() as db:
        try:
            user = User(
                user_id=user_id,
                email=email,
                password_hash=password_hash
            )

            db.add(user)
            db.commit()
            db.refresh(user)

            return user

        except IntegrityError:
            db.rollback()
            raise


def get_user_by_email(email: str):
    with SessionLocal() as db:
        return (
            db.query(User)
            .filter(User.email == email)
            .first()
        )


def get_user_by_id(user_id: str):
    with SessionLocal() as db:
        return (
            db.query(User)
            .filter(User.user_id == user_id)
            .first()
        )
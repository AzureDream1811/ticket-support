from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import User


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: UUID) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, email: str, hashed_password: str, full_name: str) -> User:
    db_user = User(
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
    )
    db.add(db_user)
    db.refresh(db_user)
    return db_user

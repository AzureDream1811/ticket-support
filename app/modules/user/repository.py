from sqlalchemy.orm import Session

from app.db.models import User


def is_email_exists(db: Session, email: str) -> bool:
     return db.query(User).filter(User.email == email).first() is not None

def get_users(db: Session, offset: int = 0, limit: int = 100) -> list[User]:
    return db.query(User).offset(offset).limit(limit).all()
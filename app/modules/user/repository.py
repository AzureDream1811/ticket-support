from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.enums import UserRole
from app.db.models import User

ADMIN_MANAGEMENT_LOCK = 1001

def is_email_exists(db: Session, email: str) -> bool:
     return db.query(User).filter(User.email == email).first() is not None

def get_users(db: Session, offset: int = 0, limit: int = 100) -> list[User]:
    return db.query(User).offset(offset).limit(limit).all()

def lock_admin_management(db: Session) -> None:
     db.execute(select(func.pg_advisory_lock(ADMIN_MANAGEMENT_LOCK)))

def count_active_admin(db: Session) -> int:
    return db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).count()
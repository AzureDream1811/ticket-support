from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException
from app.db.models import User
from app.modules.auth.schemas import UserResponse
from app.modules.user.repository import is_email_exists


def get_current_user_service(user: User) -> UserResponse:
    return UserResponse.model_validate(user)


def update_current_user_service(
    db: Session, user: User, full_name: str | None, email: str | None
)  -> UserResponse:

    if full_name:
        user.full_name = full_name

    if email and email != user.email: 
        if is_email_exists(db, email):
            raise ConflictException("User with this email already exists")
        
        user.email = email
        
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

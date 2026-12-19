from sqlalchemy.orm import Session

from app.core.security import (
    generate_session_id,
    hash_password,
    hash_session_id,
    verify_password,
)
from app.modules.auth.exceptions import UserAlreadyExistsException
from app.modules.auth.repository import create_user, get_user_by_email
from app.modules.auth.schemas import RegisterRequest, UserResponse


def register(db: Session, request: RegisterRequest) -> UserResponse:
    if get_user_by_email(db, request.email):
        raise UserAlreadyExistsException()

    with db.begin():
        hashed_password = hash_password(request.password)
        db_user = create_user(db, request.email, hashed_password, request.full_name)
       
    return UserResponse.model_validate(db_user)
    
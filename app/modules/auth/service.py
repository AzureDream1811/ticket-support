from redis import Redis
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
)
from app.modules.auth.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
)
from app.modules.auth.repository import create_user, get_user_by_email
from app.modules.auth.schemas import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    UserResponse,
)
from app.modules.auth.session import create_session, delete_session


def register_service(db: Session, request: RegisterRequest) -> UserResponse:
    if get_user_by_email(db, request.email):
        raise UserAlreadyExistsException()

    with db.begin():
        hashed_password = hash_password(request.password)
        db_user = create_user(db, request.email, hashed_password, request.full_name)

    return UserResponse.model_validate(db_user)


def login_service(db: Session, redis: Redis, request: LoginRequest) -> LoginResponse:
    db_user = get_user_by_email(db, request.email)
    if not db_user or not verify_password(request.password, db_user.hashed_password):
        raise UserNotFoundException(message="Invalid email or password")

    create_session(redis, db_user.id)

    return LoginResponse(user=UserResponse.model_validate(db_user))


def logout_service(redis: Redis, session_id: str):

    delete_session(redis, session_id)

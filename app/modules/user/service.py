from uuid import UUID

from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.db.enums import UserRole
from app.db.models import User
from app.modules.auth.repository import get_user_by_id
from app.modules.auth.schemas import UserResponse
from app.modules.user.repository import count_active_admin, is_email_exists


def get_current_user_service(user: User) -> UserResponse:
    return UserResponse.model_validate(user)


def update_current_user_service(
    db: Session, user: User, full_name: str | None, email: str | None
) -> UserResponse:

    if full_name:
        user.full_name = full_name

    if email and email != user.email:
        if is_email_exists(db, email):
            raise ConflictException("User with this email already exists")

        user.email = email

    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def get_users_service(db: Session, page: int = 1, size: int = 20) -> list[UserResponse]:
    offset = (page - 1) * size
    limit = size
    users = db.query(User).offset(offset).limit(limit).all()
    return [UserResponse.model_validate(user) for user in users]


def update_user_role_with_id(
    db: Session, user_id: UUID, role: UserRole
) -> UserResponse:
    user = get_user_by_id(db, user_id)

    if not user:
        raise NotFoundException("User not found")

    if role not in [UserRole.ADMIN, UserRole.USER, UserRole.STAFF]:
        raise RequestValidationError("Invalid role")

    if role == user.role:
        raise ConflictException("User already has this role")

    if role == UserRole.ADMIN:
        user.role = UserRole.ADMIN

    if role == UserRole.USER:
        user.role = UserRole.USER

    if role == UserRole.STAFF:
        user.role = UserRole.STAFF

    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def update_user_status_with_id(
    db: Session, user_id: UUID, is_active: bool
) -> UserResponse:
    user = get_user_by_id(db, user_id)

    if not user:
        raise NotFoundException("User not found")

    if is_active == user.is_active:
        raise ConflictException("User already has this status")

    user.is_active = is_active

    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def validate_last_admin(db: Session, target_user: User) -> None:
    if (
        target_user.role == UserRole.ADMIN
        and target_user.is_active
        and count_active_admin(db) <= 1
    ):
        raise ConflictException(
            "Cannot deactivate or change role of the last active admin"
        )

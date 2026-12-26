from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.db.enums import UserRole
from app.db.models import User
from app.modules.auth.schemas import UserResponse
from app.modules.user.repository import (
    count_active_admin,
    is_email_exists,
    lock_admin_management,
)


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


def update_user_role_service(
    db: Session, admin: User, user_id: UUID, role: UserRole
) -> UserResponse:
    try:
        lock_admin_management(db)

        db.refresh(admin)

        if not admin.is_active or admin.role != UserRole.ADMIN:
            raise ForbiddenException("Admin access required")

        target = db.get(User, user_id, populate_existing=True)

        if not target:
            raise NotFoundException("User not found")

        if role == target.role:
            raise ConflictException("User already has this role")

        if target.id == admin.id and role != UserRole.ADMIN:
            raise ForbiddenException("Admin cannot change their own role")

        if target.role == UserRole.ADMIN and role != UserRole.ADMIN:
            validate_last_admin(db, target)

        target.role = role

        db.commit()

    except Exception:
        db.rollback()
        raise

    return UserResponse.model_validate(target)


def update_user_status_service(
    db: Session, admin: User, user_id: UUID, is_active: bool
) -> UserResponse:
    try:
        lock_admin_management(db)

        db.refresh(admin)

        if not admin.is_active or admin.role != UserRole.ADMIN:
            raise ForbiddenException("Admin access required")

        target = db.get(User, user_id, populate_existing=True)

        if not target:
            raise NotFoundException("User not found")

        if is_active == target.is_active:
            raise ConflictException("User already has this status")

        if target.id == admin.id and not is_active:
            raise ForbiddenException("Admin cannot deactivate their own account")

        if target.role == UserRole.ADMIN and not is_active:
            validate_last_admin(db, target)

        target.is_active = is_active

        db.commit()

    except Exception:
        db.rollback()
        raise

    return UserResponse.model_validate(target)


def validate_last_admin(db: Session, target_user: User) -> None:
    if (
        target_user.role == UserRole.ADMIN
        and target_user.is_active
        and count_active_admin(db) <= 1
    ):
        raise ConflictException(
            "Cannot deactivate or change role of the last active admin"
        )

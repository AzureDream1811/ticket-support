from uuid import UUID

from fastapi import APIRouter, Query

from app.core.dependencies import CurrentAdmin, CurrentUser, DBSession
from app.modules.auth.schemas import UserResponse
from app.modules.user.schemas import (
    UserActiveStatusUpdateRequest,
    UserRoleUpdateRequest,
    UserUpdateRequest,
)
from app.modules.user.service import (
    get_current_user_service,
    get_users_service,
    update_current_user_service,
    update_user_role_service,
    update_user_status_service,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", status_code=200)
def read_current_user(user: CurrentUser):
    return get_current_user_service(user)


@router.patch("/me", status_code=200)
def update_current_user(
    db: DBSession, user: CurrentUser, request: UserUpdateRequest
) -> UserResponse:
    return update_current_user_service(db, user, request.full_name, request.email)


@router.get("")
def read_users(
    db: DBSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
):
    return get_users_service(db, page, size)


@router.patch("/{user_id}/role")
def update_user_role(
    db: DBSession, admin: CurrentAdmin, user_id: UUID, request: UserRoleUpdateRequest
) -> UserResponse:
    return update_user_role_service(db, admin, user_id, request.role)


@router.patch("/{user_id}/active")
def update_user_active_status(
    db: DBSession,
    admin: CurrentAdmin,
    user_id: UUID,
    request: UserActiveStatusUpdateRequest,
) -> UserResponse:
    return update_user_status_service(db, admin, user_id, request.is_active)

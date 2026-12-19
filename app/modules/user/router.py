from uuid import UUID

from fastapi import APIRouter

from app.core.dependencies import CurrentUser
from app.modules.user.service import get_current_user_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/users/me", status_code=200)
def read_current_user(user: CurrentUser):
    return get_current_user_service(user)

@router.patch("/users/me")
def update_current_user():
    pass

@router.get("/users")
def read_users():
    pass

@router.patch("/users/{user_id}/role")
def update_user_role(user_id: UUID):
    pass

@router.patch("/users/{user_id}/active")
def update_user_active_status(user_id: UUID):
    pass
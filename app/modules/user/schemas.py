
from pydantic import BaseModel, ConfigDict

from app.db.enums import UserRole


# ======== REQUEST =========
class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    full_name: str | None = None
    email: str | None = None

class UserRoleUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: UserRole

class UserActiveStatusUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    is_active: bool
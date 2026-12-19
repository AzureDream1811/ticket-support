from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.db.enums import UserRole


# ============ REQUEST ============
class RegisterRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=100)


class LoginRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


# ============ RESPONSE ============
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime

class LoginResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    session_id: str
    user: UserResponse

class LoginResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    message: str = "Login successful"
    user: UserResponse

from app.db.models import User
from app.modules.auth.schemas import UserResponse


def get_current_user_service(user: User) -> UserResponse:
    return UserResponse.model_validate(user)
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import (
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
)
from app.db.enums import UserRole
from app.db.models import User
from app.db.redis import get_redis_client
from app.db.session import get_db
from app.modules.auth.repository import get_user_by_id
from app.modules.auth.session import get_session

DBSession = Annotated[Session, Depends(get_db)]
RedisClient = Annotated[Redis, Depends(get_redis_client)]


def get_current_user(request: Request, db: DBSession, redis: RedisClient) -> User:

    session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)
    if not session_id:
        raise UnauthorizedException("No session cookie found")

    user_id = get_session(redis, session_id)
    if not user_id:
        raise UnauthorizedException("Invalid session")

    user = get_user_by_id(db, UUID(user_id))
    if user is None:
        raise NotFoundException("User not found")

    if not user.is_active:
        raise ForbiddenException("User is inactive")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: UserRole):
    def checker(user: CurrentUser):
        if user.role not in roles:
            raise ForbiddenException("User does not have the required role")
        return user

    return checker


CurrentAdmin = Annotated[User, Depends(require_role(UserRole.ADMIN))]

CurrentUserOrStaff = Annotated[
    User, Depends(require_role(UserRole.USER, UserRole.STAFF))
]

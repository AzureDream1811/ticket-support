from fastapi import APIRouter, Request, Response

from app.core.config import settings
from app.core.dependencies import DBSession, RedisClient
from app.modules.auth.schemas import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    UserResponse,
)
from app.modules.auth.service import login_service, logout_service, register_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=201)
def register(db: DBSession, request: RegisterRequest) -> UserResponse:
    return register_service(db, request)


@router.post("/login", status_code=200)
def login(
    db: DBSession, redis: RedisClient, request: LoginRequest, response: Response
) -> LoginResponse:
    result = login_service(db, redis, request)

    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=result.session_id,
        max_age=settings.SESSION_TTL,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="lax",
    )

    return LoginResponse(user=result.user)


@router.post("/logout", status_code=204)
def logout(redis: RedisClient, request: Request, response: Response) -> None:

    session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)

    if session_id:
        logout_service(redis, session_id)

    response.delete_cookie(
        key=settings.SESSION_COOKIE_NAME,
        path="/",
    )

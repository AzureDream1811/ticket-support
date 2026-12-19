from uuid import UUID

from redis import Redis

from app.core.config import settings
from app.core.security import generate_session_id, hash_session_id


def _session_key(session_id: str) -> str:
    return f"session:{hash_session_id(session_id)}"


def create_session(redis: Redis, user_id: UUID) -> str:
    session_id = generate_session_id()

    redis.set(
        name=_session_key(session_id),
        value=str(user_id),
        ex=settings.SESSION_TTL,
    )
    return session_id


def get_session(redis: Redis, session_id: str) -> str | None:

    value = redis.get(_session_key(session_id))

    if isinstance(value, bytes):
        return value.decode("utf-8")

    return value


def delete_session(redis: Redis, session_id: str) -> None:
    redis.delete(_session_key(session_id))

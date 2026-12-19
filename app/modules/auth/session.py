from uuid import UUID

from redis import Redis

from app.core.config import Settings
from app.core.security import generate_session_id, hash_session_id


def create_session(redis: Redis, user_id: UUID) -> str:
    session_id = generate_session_id()
    hashed_session_id = hash_session_id(session_id)

    redis.set(
        name=f"session:{hashed_session_id}",
        value=str(user_id),
        ex=Settings.SESSION_TTL,
    )
    return session_id


def get_session(redis: Redis, session_id: str):
    hashed_session_id = hash_session_id(session_id)
    return redis.get(f"session:{hashed_session_id}")


def delete_session(redis: Redis, session_id: str):
    hashed_session_id = hash_session_id(session_id)
    redis.delete(f"session:{hashed_session_id}")

from redis import Redis

from app.core.config import settings

redis_client = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    password=settings.REDIS_PASSWORD or None,
    db=settings.REDIS_DB,
    decode_responses=True, # Optional: Automatically decode responses to strings
    socket_connect_timeout=5,  # Optional: Set a timeout for connecting to Redis
    socket_timeout=5,  # Optional: Set a timeout for Redis operations
)

def get_redis_client() -> Redis:
    return redis_client
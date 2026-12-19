from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.redis import get_redis_client
from app.db.session import get_db

DBSession = Annotated[Session, Depends(get_db)]
RedisClient = Annotated[Session, Depends(get_redis_client)]

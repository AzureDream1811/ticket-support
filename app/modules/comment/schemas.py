from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CommentCreateRequest(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    content: str

class CommentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ticket_id: UUID
    user_id: UUID
    content: str
    created_at: datetime

class CommentListResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    comments: list[CommentResponse]
    total: int
    page: int
    size: int
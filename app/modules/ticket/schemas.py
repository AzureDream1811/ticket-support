# ============ REQUEST =============

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.db.enums import TicketPriority, TicketStatus


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    description: str


class TicketUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str | None = None
    description: str | None = None


class TicketUpdateStatusRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: TicketStatus


class TicketUpdatePriorityRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    priority: TicketPriority


class TicketAssignRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    assigned_to_id: UUID


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    assigned_to_id: UUID | None
    title: str
    description: str
    priority: TicketPriority
    status: TicketStatus
    created_at: datetime
    updated_at: datetime | None = None

class TicketListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tickets: list[TicketResponse]
    total: int
    page: int
    size: int
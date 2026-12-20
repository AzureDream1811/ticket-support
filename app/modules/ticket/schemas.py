# ============ REQUEST =============

from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.db.enums import TicketStatus


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    description: str


class TicketUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str | None = None
    description: str | None = None
    priority: str | None = None
    status: str | None = None


class TicketUpdateStatusRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: TicketStatus


class TicketAssignRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    assigned_to_id: UUID


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    assigned_to_id: str | None
    title: str
    description: str
    priority: str
    status: str
    created_at: str
    updated_at: str | None = None

class TicketListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tickets: list[TicketResponse]
    total: int
    page: int
    size: int
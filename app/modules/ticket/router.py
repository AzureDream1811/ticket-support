from uuid import UUID

from fastapi import APIRouter, Query

from app.core.dependencies import (
    CurrentAdmin,
    CurrentUser,
    CurrentUserOrStaff,
    DBSession,
)
from app.db.enums import TicketPriority, TicketStatus
from app.modules.ticket.schemas import (
    TicketAssignRequest,
    TicketCreateRequest,
    TicketListResponse,
    TicketResponse,
    TicketUpdatePriorityRequest,
    TicketUpdateRequest,
    TicketUpdateStatusRequest,
)
from app.modules.ticket.service import (
    assign_ticket_service,
    create_ticket_service,
    get_ticket_service,
    get_tickets_service,
    update_ticket_priority_service,
    update_ticket_service,
    update_ticket_status_service,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", status_code=201)
def create_ticket(
    db: DBSession, user: CurrentUser, request: TicketCreateRequest
) -> TicketResponse:
    return create_ticket_service(db=db, user=user, request=request)


@router.get("")
def get_tickets(
    db: DBSession,
    user: CurrentUser,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    search: str | None = None,
) -> TicketListResponse:
    return get_tickets_service(
        db=db,
        user=user,
        page=page,
        size=size,
        status=status,
        priority=priority,
        search=search,
    )


@router.get("/{ticket_id}")
def get_ticket(db: DBSession, user: CurrentUser, ticket_id: UUID) -> TicketResponse:
    return get_ticket_service(db=db, ticket_id=ticket_id)


@router.patch("/{ticket_id}")
def update_ticket(
    db: DBSession, user: CurrentUser, ticket_id: UUID, request: TicketUpdateRequest
) -> TicketResponse:
    return update_ticket_service(db=db, user=user, ticket_id=ticket_id, request=request)


@router.patch("/{ticket_id}/assign")
def assign_ticket(
    db: DBSession, user: CurrentAdmin, ticket_id: UUID, request: TicketAssignRequest
):
    return assign_ticket_service(db=db, user=user, ticket_id=ticket_id, request=request)


@router.patch("/{ticket_id}/status")
def update_ticket_status(
    db: DBSession,
    user: CurrentUserOrStaff,
    ticket_id: UUID,
    request: TicketUpdateStatusRequest,
):
    return update_ticket_status_service(
        db=db, user=user, ticket_id=ticket_id, request=request
    )


@router.patch("/{ticket_id}/priority")
def update_ticket_priority(
    db: DBSession,
    user: CurrentUserOrStaff,
    ticket_id: UUID,
    request: TicketUpdatePriorityRequest,
):
    return update_ticket_priority_service(
        db=db, user=user, ticket_id=ticket_id, request=request
    )

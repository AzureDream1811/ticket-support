from uuid import UUID

from fastapi import APIRouter

from app.core.dependencies import (
    CurrentAdmin,
    CurrentUser,
    CurrentUserOrStaff,
    DBSession,
)
from app.modules.ticket.schemas import TicketCreateRequest, TicketResponse
from app.modules.ticket.service import create_ticket_service

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("", status_code=201)
def create_ticket(db: DBSession, user: CurrentUser, request: TicketCreateRequest) -> TicketResponse:
    return create_ticket_service(db=db, user=user, request=request)

@router.get("")
def get_tickets(db: DBSession, user: CurrentUser):
    pass

@router.get("/{ticket_id}")
def get_ticket(db: DBSession, user: CurrentUser, ticket_id: UUID):
    pass

@router.patch("/{ticket_id}")
def update_ticket(db: DBSession, user: CurrentUser, ticket_id: UUID):
    pass

@router.patch("/{ticket_id}/assign")
def assign_ticket(db: DBSession, user: CurrentAdmin, ticket_id: UUID):
    pass

@router.patch("/{ticket_id}/status")
def update_ticket_status(db: DBSession, user: CurrentUserOrStaff, ticket_id: UUID):
    pass
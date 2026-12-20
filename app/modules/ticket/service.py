from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.db.enums import UserRole
from app.db.models import User
from app.modules.ticket.repository import (
    create_ticket,
    get_ticket_by_id,
    get_tickets,
    get_total_tickets,
    get_user_tickets,
)
from app.modules.ticket.schemas import (
    TicketAssignRequest,
    TicketCreateRequest,
    TicketListResponse,
    TicketResponse,
    TicketUpdateStatusRequest,
)


def create_ticket_service(
    db: Session, user: User, request: TicketCreateRequest
) -> TicketResponse:
    with db.begin():
        ticket = create_ticket(
            db=db, title=request.title, description=request.description, user_id=user.id
        )

        return TicketResponse.model_validate(ticket)


def get_tickets_service(
    db: Session, user: User, page: int = 1, size: int = 100
) -> TicketListResponse:
    total = get_total_tickets(db=db)
    offset = (page - 1) * size
    tickets = []

    if user.role == UserRole.ADMIN:
        tickets = get_tickets(db=db, offset=offset, limit=size)

    elif user.role == UserRole.STAFF:
        tickets = get_user_tickets(
            db=db, offset=offset, limit=size, assigned_to_id=user.id
        )

    elif user.role == UserRole.USER:
        tickets = get_user_tickets(db=db, user_id=user.id, offset=offset, limit=size)

    else:
        raise ForbiddenException("You do not have permission to access tickets.")

    return TicketListResponse(
        tickets=[TicketResponse.model_validate(ticket) for ticket in tickets],
        total=total,
        page=page,
        size=size,
    )


def get_ticket_service(db: Session, ticket_id: UUID) -> TicketResponse:
    ticket = get_ticket_by_id(db=db, ticket_id=ticket_id)
    if not ticket:
        raise NotFoundException("Ticket not found.")
    return TicketResponse.model_validate(ticket)


def assign_ticket_service(
    db: Session, user: User, ticket_id: UUID, request: TicketAssignRequest
) -> TicketResponse:

    if user.role != UserRole.ADMIN:
        raise ForbiddenException("You do not have permission to assign tickets.")

    try:
        assigned_user = db.query(User).filter(User.id == request.assigned_to_id).first()

        if not assigned_user:
            raise NotFoundException("Assigned user not found.")

        if assigned_user.role != UserRole.STAFF:
            raise ForbiddenException("Assigned user must be a staff member.")

        if assigned_user.is_active is False:
            raise ForbiddenException("Assigned user must be an active staff member.")

        ticket = get_ticket_by_id(db=db, ticket_id=ticket_id)

        if not ticket:
            raise NotFoundException("Ticket not found.")

        ticket.assigned_to_id = request.assigned_to_id

        db.commit()
    except Exception:
        db.rollback()
        raise

    return TicketResponse.model_validate(ticket)


def update_ticket_status_service(
    db: Session, user: User, ticket_id: UUID, request: TicketUpdateStatusRequest
) -> TicketResponse:
    ticket = get_ticket_by_id(db=db, ticket_id=ticket_id)
    if not ticket:
        raise NotFoundException("Ticket not found.")

    if user.role == UserRole.USER and ticket.user_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    if user.role == UserRole.STAFF and ticket.assigned_to_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    ticket.status = request.status
    db.commit()

    return TicketResponse.model_validate(ticket)

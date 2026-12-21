from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.db.enums import TicketPriority, TicketStatus, UserRole
from app.db.models import User
from app.modules.comment.service import _validate_ticket_access
from app.modules.ticket.repository import (
    create_ticket,
    get_ticket_by_id,
    get_tickets,
)
from app.modules.ticket.schemas import (
    TicketAssignRequest,
    TicketCreateRequest,
    TicketListResponse,
    TicketResponse,
    TicketUpdatePriorityRequest,
    TicketUpdateRequest,
    TicketUpdateStatusRequest,
)


def create_ticket_service(
    db: Session, user: User, request: TicketCreateRequest
) -> TicketResponse:
    try:
        ticket = create_ticket(
            db=db, title=request.title, description=request.description, user_id=user.id
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    return TicketResponse.model_validate(ticket)


def get_tickets_service(
    db: Session,
    user: User,
    page: int = 1,
    size: int = 10,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    search: str | None = None,
) -> TicketListResponse:

    offset = (page - 1) * size
    user_id = None
    assigned_to_id = None

    if user.role == UserRole.USER:
        user_id = user.id

    elif user.role == UserRole.STAFF:
        assigned_to_id = user.id

    elif user.role != UserRole.ADMIN:
        raise ForbiddenException("You do not have permission to access tickets.")

    tickets, total = get_tickets(
        db=db,
        offset=offset,
        limit=size,
        user_id=user_id,
        assigned_to_id=assigned_to_id,
        status=status,
        priority=priority,
        search=search,
    )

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


def update_ticket_service(
    db: Session, user: User, ticket_id: UUID, request: TicketUpdateRequest
) -> TicketResponse:
    ticket = get_ticket_by_id(db=db, ticket_id=ticket_id, for_update=True)
    if not ticket:
        raise NotFoundException("Ticket not found.")

    if user.role == UserRole.USER and ticket.user_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    if user.role == UserRole.STAFF and ticket.assigned_to_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    if request.title is not None:
        ticket.title = request.title

    if request.description is not None:
        ticket.description = request.description

    db.commit()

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

        ticket = get_ticket_by_id(db=db, ticket_id=ticket_id, for_update=True)

        if not ticket:
            raise NotFoundException("Ticket not found.")

        ticket.assigned_to_id = request.assigned_to_id

        db.commit()
    except Exception:
        db.rollback()
        raise

    return TicketResponse.model_validate(ticket)


ALLOWED_TRANSITIONS = {
    TicketStatus.OPEN: {TicketStatus.IN_PROGRESS},
    TicketStatus.IN_PROGRESS: {TicketStatus.RESOLVED},
    TicketStatus.RESOLVED: {TicketStatus.CLOSED},
    TicketStatus.CLOSED: set(),
}


def update_ticket_status_service(
    db: Session, user: User, ticket_id: UUID, request: TicketUpdateStatusRequest
) -> TicketResponse:

    # Validate ticket existence and user permissions
    try:
        ticket = get_ticket_by_id(db=db, ticket_id=ticket_id, for_update=True)
        if not ticket:
            raise NotFoundException("Ticket not found.")

        # Validate user role and access
        if user.role not in {UserRole.ADMIN, UserRole.STAFF}:
            raise ForbiddenException(
                "You do not have permission to update ticket status."
            )

        _validate_ticket_access(db=db, user=user, ticket=ticket)

        # Validate status transitions
        if request.status not in ALLOWED_TRANSITIONS[ticket.status]:
            raise ConflictException(
                f"Invalid status transition from {ticket.status.value} to {request.status.value}."
            )

        if (request.status == TicketStatus.IN_PROGRESS and ticket.assigned_to_id is None):
            raise ConflictException(
                "Ticket must be assigned to a staff member before processing."
            )

        ticket.status = request.status
        db.commit()

    except Exception:
        db.rollback()
        raise

    return TicketResponse.model_validate(ticket)


def update_ticket_priority_service(
    db: Session, user: User, ticket_id: UUID, request: TicketUpdatePriorityRequest
) -> TicketResponse:
    ticket = get_ticket_by_id(db=db, ticket_id=ticket_id, for_update=True)
    if not ticket:
        raise NotFoundException("Ticket not found.")

    if user.role == UserRole.USER and ticket.user_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    if user.role == UserRole.STAFF and ticket.assigned_to_id != user.id:
        raise ForbiddenException("You do not have permission to update this ticket.")

    ticket.priority = request.priority
    db.commit()

    return TicketResponse.model_validate(ticket)

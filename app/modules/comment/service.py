from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.db.enums import UserRole
from app.db.models import Ticket, User
from app.modules.comment.repository import create_comment, get_comments_by_ticket
from app.modules.comment.schemas import (
    CommentCreateRequest,
    CommentListResponse,
    CommentResponse,
)
from app.modules.ticket.repository import get_ticket_by_id


def create_comment_service(
    db: Session, user: User, ticket_id: UUID, request: CommentCreateRequest
) -> CommentResponse:
    try:
        ticket = get_ticket_by_id(db, ticket_id, for_update=True)
        if not ticket:
            raise NotFoundException(f"Ticket with id {ticket_id} not found.")

        _validate_ticket_access(db, user, ticket)

        if ticket.status == "closed":
            raise ForbiddenException("Cannot add comment to a closed ticket.")

        comment = create_comment(db, user.id, ticket_id, request.content)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return CommentResponse.model_validate(comment)


def get_comments_service(
    db: Session, user: User, ticket_id: UUID, page: int = 1, size: int = 10
) -> CommentListResponse:

    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise NotFoundException(f"Ticket with id {ticket_id} not found.")

    _validate_ticket_access(db, user, ticket)

    offset = (page - 1) * size
    limit = size
    comments, total = get_comments_by_ticket(db, ticket_id, offset, limit)

    return CommentListResponse(
        comments=[CommentResponse.model_validate(comment) for comment in comments],
        total=total,
        page=page,
        size=size,
    )


def _validate_ticket_access(db: Session, user: User, ticket: Ticket):

    if user.role == UserRole.ADMIN:
        return

    if user.role == UserRole.STAFF and ticket.assigned_to_id == user.id:
        return

    if user.role == UserRole.USER and ticket.user_id == user.id:
        return

    if ticket.user_id != user.id and user.role != UserRole.ADMIN:
        return

    raise ForbiddenException("You do not have access to this ticket.")

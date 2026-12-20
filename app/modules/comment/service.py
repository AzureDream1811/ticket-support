from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.db.models import User
from app.modules.comment.repository import create_comment
from app.modules.comment.schemas import CommentCreateRequest, CommentResponse
from app.modules.ticket.repository import get_ticket_by_id


def create_comment_service(
    db: Session, user: User, ticket_id: UUID, request: CommentCreateRequest
) -> CommentResponse:
    try:
        ticket = get_ticket_by_id(db, ticket_id)
        if not ticket:
            raise NotFoundException(f"Ticket with id {ticket_id} not found.")

        comment = create_comment(db, user.id, ticket_id, request.content)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return CommentResponse.model_validate(comment)

from sqlalchemy.orm import Session

from app.db.models import User
from app.modules.ticket.repository import create_ticket
from app.modules.ticket.schemas import TicketCreateRequest, TicketResponse


def create_ticket_service(
    db: Session, user: User, request: TicketCreateRequest
) -> TicketResponse:
    with db.begin():
        ticket = create_ticket(
            db=db, title=request.title, description=request.description, user_id=user.id
        )

        return TicketResponse.model_validate(ticket)

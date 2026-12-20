from uuid import UUID

from sqlalchemy.orm import Session

from app.db.enums import TicketPriority, TicketStatus
from app.db.models import Ticket


def create_ticket(db: Session, title: str, description: str, user_id: UUID) -> Ticket:
    db_ticket = Ticket(title=title, description=description, user_id=user_id)
    db.add(db_ticket)
    db.flush()
    return db_ticket


def get_total_tickets(db: Session) -> int:
    return db.query(Ticket).count()


def get_tickets(db: Session, offset: int = 0, limit: int = 100) -> list[Ticket]:
    return db.query(Ticket).offset(offset).limit(limit).all()


def get_user_tickets(
    db: Session,
    offset: int,
    limit: int,
    user_id: UUID | None = None,
    assigned_to_id: UUID | None = None,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    search: str | None = None,
) -> list[Ticket]:
    query = db.query(Ticket)

    if user_id:
        query = query.filter(Ticket.user_id == user_id)

    if assigned_to_id:
        query = query.filter(Ticket.assigned_to_id == assigned_to_id)

    if status:
        query = query.filter(Ticket.status == status)

    if priority:
        query = query.filter(Ticket.priority == priority)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Ticket.title.ilike(search_pattern))
            | (Ticket.description.ilike(search_pattern))
        )

    return query.offset(offset).limit(limit).all()

def get_ticket_by_id(db: Session, ticket_id: UUID) -> Ticket | None:
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()

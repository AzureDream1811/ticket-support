from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import Ticket


def create_ticket(db: Session, title: str, description: str, user_id: UUID) -> Ticket:
    db_ticket = Ticket(title=title, description=description, user_id=user_id)
    db.add(db_ticket)
    db.flush()
    return db_ticket

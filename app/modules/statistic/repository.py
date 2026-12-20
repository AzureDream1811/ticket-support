from sqlalchemy.orm import Session

from app.db.enums import TicketPriority, TicketStatus, UserRole
from app.db.models import Ticket, User


# User Statistics
def count_users(db: Session) -> int:
    return db.query(User).count()

def count_active_users(db: Session) -> int:
    return db.query(User).filter(User.is_active == True).count()

def count_users_by_role(db: Session, role: UserRole) -> int:
    return db.query(User).filter(User.role == role).count()

# Ticket Statistics
def count_tickets(db: Session) -> int:
    return db.query(Ticket).count()

def count_tickets_by_status(db: Session, status: TicketStatus) -> int:
    return db.query(Ticket).filter(Ticket.status == status).count()

def count_tickets_by_priority(db: Session, priority: TicketPriority) -> int:
    return db.query(Ticket).filter(Ticket.priority == priority).count()

def count_assigned_tickets(db: Session) -> int:
    return db.query(Ticket).filter(Ticket.assigned_to_id.isnot(None)).count()

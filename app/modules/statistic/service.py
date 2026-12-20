from sqlalchemy.orm import Session

from app.db.enums import TicketPriority, TicketStatus, UserRole
from app.modules.statistic.repository import (
    count_active_users,
    count_assigned_tickets,
    count_tickets,
    count_tickets_by_priority,
    count_tickets_by_status,
    count_users,
    count_users_by_role,
)
from app.modules.statistic.schemas import (
    TicketStatisticsResponse,
    UserStatisticsResponse,
)


def get_user_statistics_service(db: Session):
    total_users = count_users(db)
    active_users = count_active_users(db)
    inactive_users = total_users - active_users

    admin_users = count_users_by_role(db, UserRole.ADMIN)
    staff_users = count_users_by_role(db, UserRole.STAFF)
    normal_users = count_users_by_role(db, UserRole.USER)

    return UserStatisticsResponse(
        total_users=total_users,
        active_users=active_users,
        inactive_users=inactive_users,
        users_by_role={
            UserRole.ADMIN: admin_users,
            UserRole.STAFF: staff_users,
            UserRole.USER: normal_users,
        },
    )


def get_ticket_statistics_service(db: Session):
    total_tickets = count_tickets(db)

    open_tickets = count_tickets_by_status(db, TicketStatus.OPEN)
    closed_tickets = count_tickets_by_status(db, TicketStatus.CLOSED)
    in_progress_tickets = count_tickets_by_status(db, TicketStatus.IN_PROGRESS)
    resolved_tickets = count_tickets_by_status(db, TicketStatus.RESOLVED)

    low_priority_tickets = count_tickets_by_priority(db, TicketPriority.LOW)
    medium_priority_tickets = count_tickets_by_priority(db, TicketPriority.MEDIUM)
    high_priority_tickets = count_tickets_by_priority(db, TicketPriority.HIGH)
    urgent_priority_tickets = count_tickets_by_priority(db, TicketPriority.URGENT)

    assigned_tickets = count_assigned_tickets(db)
    unassigned_tickets = total_tickets - assigned_tickets

    return TicketStatisticsResponse(
        total_tickets=total_tickets,
        tickets_by_status={
            TicketStatus.OPEN: open_tickets,
            TicketStatus.CLOSED: closed_tickets,
            TicketStatus.IN_PROGRESS: in_progress_tickets,
            TicketStatus.RESOLVED: resolved_tickets,
        },
        tickets_by_priority={
            TicketPriority.LOW: low_priority_tickets,
            TicketPriority.MEDIUM: medium_priority_tickets,
            TicketPriority.HIGH: high_priority_tickets,
            TicketPriority.URGENT: urgent_priority_tickets,
        },
        assigned_tickets=assigned_tickets,
        unassigned_tickets=unassigned_tickets,
    )

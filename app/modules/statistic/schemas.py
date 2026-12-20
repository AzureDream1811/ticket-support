from pydantic import BaseModel

from app.db.enums import UserRole


class UserStatisticsResponse(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    users_by_role: dict[UserRole, int]

class TicketStatisticsResponse(BaseModel):
    total_tickets: int
    tickets_by_status: dict[str, int]
    tickets_by_priority: dict[str, int]
    assigned_tickets: int
    unassigned_tickets: int
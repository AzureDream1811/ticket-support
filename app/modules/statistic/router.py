from fastapi import APIRouter

from app.core.dependencies import CurrentAdmin, DBSession
from app.modules.statistic.schemas import (
    TicketStatisticsResponse,
    UserStatisticsResponse,
)
from app.modules.statistic.service import (
    get_ticket_statistics_service,
    get_user_statistics_service,
)

router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/users")
def get_user_statistics(db: DBSession, admin: CurrentAdmin) -> UserStatisticsResponse:
    return get_user_statistics_service(db)


@router.get("/tickets")
def get_ticket_statistics(
    db: DBSession, admin: CurrentAdmin
) -> TicketStatisticsResponse:
    return get_ticket_statistics_service(db)

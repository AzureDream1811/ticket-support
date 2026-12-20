from uuid import UUID

from fastapi import APIRouter, Query

from app.core.dependencies import CurrentUser, DBSession
from app.modules.comment.schemas import CommentCreateRequest, CommentResponse
from app.modules.comment.service import create_comment_service, get_comments_service

router = APIRouter(prefix="/tickets/{ticket_id}/comments", tags=["comments"])


@router.post("", status_code=201)
def create_comment(
    db: DBSession, user: CurrentUser, ticket_id: UUID, request: CommentCreateRequest
) -> CommentResponse:
    return create_comment_service(db, user, ticket_id, request)


@router.get("")
def get_comments(
    db: DBSession,
    user: CurrentUser,
    ticket_id: UUID,
    page: int = Query(ge=1),
    size: int = Query(ge=1, le=100),
):
    return get_comments_service(db, user, ticket_id, page, size)

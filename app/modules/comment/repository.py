from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import Comment


def create_comment(
    db: Session, user_id: UUID, ticket_id: UUID, content: str
) -> Comment:

    comment = Comment(user_id=user_id, ticket_id=ticket_id, content=content)
    db.add(comment)
    db.flush()
    return comment


def get_comments_by_ticket(
    db: Session, ticket_id: UUID, offset: int = 0, limit: int = 10
) -> tuple[list[Comment], int]:
    query = (
        db.query(Comment)
        .filter(Comment.ticket_id == ticket_id)
        .order_by(Comment.created_at.asc())
    )
    total = query.count()
    comments = query.offset(offset).limit(limit).all()
    return comments, total

from fastapi import FastAPI

from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import AppException
from app.modules.auth.router import router as auth_router
from app.modules.comment.router import router as comment_router
from app.modules.statistic.router import router as statistic_router
from app.modules.ticket.router import router as ticket_router
from app.modules.user.router import router as user_router

app = FastAPI()

app.include_router(auth_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")
app.include_router(ticket_router, prefix="/api/v1")
app.include_router(comment_router, prefix="/api/v1")
app.include_router(statistic_router, prefix="/api/v1")

app.add_exception_handler(AppException, app_exception_handler)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

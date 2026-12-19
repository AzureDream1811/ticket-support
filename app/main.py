from fastapi import FastAPI

from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import AppException
from app.modules.auth.router import router as auth_router

app = FastAPI()

app.include_router(auth_router, prefix="/api/v1")

app.add_exception_handler(AppException, app_exception_handler)


@app.get("/health")
def health_check():
    return {"status": "healthy"}

from fastapi import FastAPI

from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import AppException

app = FastAPI()

app.add_exception_handler(AppException, app_exception_handler)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
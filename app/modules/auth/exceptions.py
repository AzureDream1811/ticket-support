from app.core.exceptions import AppException


class UserAlreadyExistsException(AppException):
    status_code = 409

    def __init__(self, message: str = "User with this email already exists"):
        super().__init__(message)

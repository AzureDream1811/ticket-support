class AppException(Exception):
    status_code: int = 400
    default_message: str = "An error occurred"

    def __init__(self, message: str | None):
        self.message = message if message is not None else self.default_message
        super().__init__(self.message)


class BadRequestException(AppException):
    status_code: int = 400
    default_message: str = "Bad request"


class UnauthorizedException(AppException):
    status_code: int = 401
    default_message: str = "Unauthorized access"


class ForbiddenException(AppException):
    status_code: int = 403
    default_message: str = "Forbidden"


class NotFoundException(AppException):
    status_code: int = 404
    default_message: str = "Resource not found"


class ConflictException(AppException):
    status_code: int = 409
    default_message: str = "Conflict"

class RequestValidationError(AppException):
    status_code: int = 422
    default_message: str = "Request validation error"


class ServiceUnavailableException(AppException):
    status_code: int = 503
    default_message: str = "Service unavailable"

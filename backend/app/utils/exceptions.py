"""Custom exceptions."""


class APIException(Exception):
    """Base API exception."""
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class NotFoundException(APIException):
    """Resource not found."""
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(404, detail)


class UnauthorizedException(APIException):
    """Unauthorized access."""
    def __init__(self, detail: str = "Unauthorized"):
        super().__init__(401, detail)


class ConflictException(APIException):
    """Resource conflict."""
    def __init__(self, detail: str = "Conflict"):
        super().__init__(409, detail)


class BadRequestException(APIException):
    """Bad request."""
    def __init__(self, detail: str = "Bad request"):
        super().__init__(400, detail)

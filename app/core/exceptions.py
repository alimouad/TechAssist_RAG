"""Centralized custom exceptions and FastAPI error handlers."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Base application exception with an HTTP status code and message."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class BadRequestException(AppException):
    """400 - Invalid input or request."""

    def __init__(self, detail: str = "Bad request"):
        super().__init__(status_code=400, detail=detail)


class UnauthorizedException(AppException):
    """401 - Missing, invalid, or expired authentication."""

    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(status_code=401, detail=detail)


class ForbiddenException(AppException):
    """403 - User is authenticated but not allowed to access this resource."""

    def __init__(self, detail: str = "Not enough permissions"):
        super().__init__(status_code=403, detail=detail)


class NotFoundException(AppException):
    """404 - Requested resource does not exist."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=404, detail=detail)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global error handlers to the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        # Return clean JSON for any custom AppException
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception):
        # Catch-all for unexpected server errors so raw tracebacks don't leak
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

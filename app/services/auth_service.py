"""Authentication business logic: register, login, and JWT user lookup."""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import (
    BadRequestException,
    ForbiddenException,
    UnauthorizedException,
)
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User

# Reads "Authorization: Bearer <token>" header from protected requests
bearer_scheme = HTTPBearer(auto_error=False)


def register_user(db: Session, email: str, password: str) -> User:
    """Create a new user account if the email is not already taken."""
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise BadRequestException("Email is already registered")

    user = User(
        email=email,
        hashed_password=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> str:
    """Verify email/password and return a signed JWT access token."""
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        raise UnauthorizedException("Invalid email or password")

    if not user.is_active:
        raise ForbiddenException("User account is inactive")

    # Store user ID in the "sub" (subject) claim of the JWT
    return create_access_token({"sub": str(user.id)})


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """FastAPI dependency that extracts and validates the logged-in user from JWT."""
    if credentials is None:
        raise UnauthorizedException("Missing authentication token")

    payload = decode_access_token(credentials.credentials)
    if not payload or "sub" not in payload:
        raise UnauthorizedException("Invalid or expired token")

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise UnauthorizedException("Invalid token subject")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise UnauthorizedException("User not found")

    if not user.is_active:
        raise ForbiddenException("User account is inactive")

    return user

"""Pydantic schema for user responses (never exposes hashed_password)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserResponse(BaseModel):
    """Public user data returned by endpoints like GET /auth/me."""

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

    # Allow Pydantic to read fields directly from an SQLAlchemy User model
    model_config = ConfigDict(from_attributes=True)

"""Pydantic schemas for authentication requests and token responses."""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Data expected when a new user registers."""

    email: EmailStr
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    """Data expected when a user logs in."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    mode_preference: str = "guided"
    frequency: str = Field(default="monthly", pattern="^(biweekly|monthly|quarterly)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class UserPublic(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    mode_preference: str
    frequency: str
    silent_mode: bool
    role: str
    expo_push_token: str | None = None
    timezone: str

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserPublic


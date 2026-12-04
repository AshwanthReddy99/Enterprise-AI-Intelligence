
from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator
)


UserRole = Literal[
    "admin",
    "analyst",
    "employee"
]


class RegisterRequest(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value):

        value = value.strip()

        if len(value) < 2:

            raise ValueError(
                "Full name is required"
            )

        return value


class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


class UserResponse(BaseModel):

    id: str

    full_name: str

    email: EmailStr

    role: UserRole

    is_active: bool

    created_at: str


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int

    user: UserResponse


class UpdateRoleRequest(BaseModel):

    role: UserRole


class UpdateStatusRequest(BaseModel):

    is_active: bool

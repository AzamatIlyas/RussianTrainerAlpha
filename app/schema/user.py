from typing import Optional
import re

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
from .level import SLevelResponse
from datetime import datetime


SCRIPT_PATTERN = re.compile(r"(<\s*script|javascript:|on\w+\s*=|<|>)", re.IGNORECASE)
PASSWORD_PATTERN = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z\d\s]).{8,72}$")


def _has_script_payload(value: str) -> bool:
    return bool(SCRIPT_PATTERN.search(value))


class SLogin(BaseModel):

    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str):
        email = value.strip().lower()
        if len(email) > 254:
            raise ValueError("Email is too long")
        if " " in email:
            raise ValueError("Invalid email format")
        if _has_script_payload(email):
            raise ValueError("Invalid email format")
        return email

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        password = value
        if _has_script_payload(password):
            raise ValueError("Invalid password format")
        if len(password) == 0 or len(password) > 128:
            raise ValueError("Invalid password length")
        return password

class SUserRegistration(SLogin):
    first_name: str
    last_name: str

    @field_validator("password")
    @classmethod
    def validate_registration_password(cls, value: str):
        password = value
        if _has_script_payload(password):
            raise ValueError("Invalid password format")
        if not PASSWORD_PATTERN.match(password):
            raise ValueError(
                "Password must be 8-72 chars and include upper/lower letters, digit and special symbol"
            )
        return password

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_names(cls, value: str):
        normalized = value.strip()
        if len(normalized) < 2 or len(normalized) > 50:
            raise ValueError("Name length must be between 2 and 50")
        if _has_script_payload(normalized):
            raise ValueError("Invalid name format")
        return normalized

class SUserResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    xp: int
    is_admin: bool
    created_at: datetime
    level_id: Optional[int] = None
    level: Optional[SLevelResponse] = None

    model_config = ConfigDict(from_attributes=True)


class SUserUpdate(BaseModel):

    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    level_id: Optional[int] = None


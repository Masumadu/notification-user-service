import uuid
from typing import Optional

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from quantum_notify_auth.utils import validate_format_phone, validate_password
from typing_extensions import Annotated


class AdminProfileSchema(BaseModel):
    first_name: str
    last_name: str

    class Config:
        from_attributes = True


class AdminRegistrationSchema(BaseModel):
    username: str
    email: EmailStr
    phone: Annotated[str, BeforeValidator(validate_format_phone)]
    password: Annotated[str, BeforeValidator(validate_password)]
    first_name: str
    last_name: str


class AdminLoginSchema(BaseModel):
    username: str
    password: Annotated[str, BeforeValidator(validate_password)]


class AdminProfileUpdateSchema(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]


class AdminPasswordRequestSchema(BaseModel):
    id: uuid.UUID
    temporal_password: Annotated[str, BeforeValidator(validate_password)]


class AdminPasswordResetSchema(BaseModel):
    username: str
    temporal_password: Annotated[str, BeforeValidator(validate_password)]
    new_password: Annotated[str, BeforeValidator(validate_password)]


class AdminChangePasswordSchema(BaseModel):
    old_password: str
    new_password: Annotated[str, BeforeValidator(validate_password)]

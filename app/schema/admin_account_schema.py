import uuid
from typing import Optional, Union

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from typing_extensions import Annotated

from app.utils import validate_password, validate_phone_number

from .user_account_schema import UserAccountSchema


class AdminProfileSchema(BaseModel):
    first_name: str
    last_name: str
    other_email: Optional[EmailStr]
    other_phone: Optional[str]

    class Config:
        from_attributes = True


class AdminAccountSchema(UserAccountSchema):
    admin_profile: Union[AdminProfileSchema, None]


class AdminRegistrationSchema(BaseModel):
    username: str
    email: EmailStr
    phone: Annotated[str, BeforeValidator(validate_phone_number)]
    password: Annotated[str, BeforeValidator(validate_password)]
    first_name: str
    last_name: str


class AdminLoginSchema(BaseModel):
    username: str
    password: Annotated[str, BeforeValidator(validate_password)]


class AdminProfileUpdateSchema(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]
    other_email: Optional[EmailStr]
    other_phone: Optional[Annotated[str, BeforeValidator(validate_phone_number)]]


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

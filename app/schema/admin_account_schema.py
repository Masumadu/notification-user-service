import uuid
from typing import Optional

from pydantic import BaseModel, EmailStr, root_validator, validator

from app.utils import remove_none_fields, validate_password, validate_phone_number

from .dynamic_schema import FieldAttribute, inject_new_fields, new_fields
from .user_account_schema import UserAccountSchema


class AdminProfileSchema(BaseModel):
    first_name: str
    last_name: str
    other_email: Optional[EmailStr]
    other_phone: Optional[str]

    class Config:
        orm_mode = True


class AdminAccountSchema(UserAccountSchema):
    profile: Optional[AdminProfileSchema]

    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[FieldAttribute(fields=["profile"], method="get_profile")],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class AdminRegistrationSchema(BaseModel):
    username: str
    email: EmailStr
    phone: str
    password: str
    first_name: str
    last_name: str

    _phone_validator = validator("phone", allow_reuse=True)(validate_phone_number)
    _password_validator = validator("password", allow_reuse=True)(validate_password)


class AdminLoginSchema(BaseModel):
    username: str
    password: str

    _password_validator = validator("password", allow_reuse=True)(validate_password)


class AdminUpdateSchema(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]
    other_email: Optional[EmailStr]
    other_phone: Optional[str]

    _phone_validator = validator("other_phone", allow_reuse=True)(validate_phone_number)

    @root_validator
    def validate_fields(cls, values):  # noqa
        return remove_none_fields(values)


class AdminPasswordRequestSchema(BaseModel):
    id: uuid.UUID
    temporal_password: str

    _password_validator = validator("temporal_password", allow_reuse=True)(
        validate_password
    )


class AdminPasswordResetSchema(BaseModel):
    username: str
    temporal_password: str
    new_password: str

    _temporal_password_validator = validator("temporal_password", allow_reuse=True)(
        validate_password
    )
    _new_password_validator = validator("new_password", allow_reuse=True)(
        validate_password
    )


class AdminChangePasswordSchema(BaseModel):
    old_password: str
    new_password: str

    _password_validator = validator("new_password", allow_reuse=True)(validate_password)

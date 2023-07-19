import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, root_validator, validator

from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import validate_password, validate_phone_number

from .dynamic_schema import (
    FieldAttribute,
    generate_dynamic_schema,
    inject_new_fields,
    new_fields,
)


class UserAccountSchema(BaseModel):
    id: uuid.UUID
    email: EmailStr
    phone: str
    avatar: Optional[str]
    auth_provider_id: Optional[uuid.UUID]
    is_verified: bool
    api_key_enabled: bool
    last_active: Optional[datetime]
    type: Optional[AccountTypeEnum]
    comment: Optional[dict]
    status: AccountStatusEnum
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class AccountRegistrationSchema(BaseModel):
    phone: str
    email: EmailStr
    password: str

    _phone_validator = validator("phone", allow_reuse=True)(validate_phone_number)
    _password_validator = validator("password", allow_reuse=True)(validate_password)


class UserAccountIdSchema(BaseModel):
    id: uuid.UUID


class AccountLoginSchema(BaseModel):
    phone: str
    password: str

    _phone_validator = validator("phone", allow_reuse=True)(validate_phone_number)
    _password_validator = validator("password", allow_reuse=True)(validate_password)


class AuthTokenSchema(BaseModel):
    id: uuid.UUID
    access_token: str
    refresh_token: str


class IndividualAccountSchema(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: Optional[datetime]
    address: Optional[dict]

    class Config:
        orm_mode = True


class BusinessAccountSchema(BaseModel):
    bus_name: str
    bus_phone: str
    bus_email: EmailStr
    bus_category: Optional[str]
    bus_address: Optional[dict]
    bus_cert: Optional[str]

    _phone_validator = validator("bus_phone", allow_reuse=True)(validate_phone_number)

    class Config:
        orm_mode = True


class RefreshTokenSchema(BaseModel):
    refresh_token: str
    id: str


class IndividualProfileSchema(
    generate_dynamic_schema(
        base_schema=UserAccountSchema,
        profile=(IndividualAccountSchema, None),
    )
):
    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[
                FieldAttribute(fields=["profile"], method="get_profile"),
            ],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class BusinessProfileSchema(
    generate_dynamic_schema(
        base_schema=UserAccountSchema,
        profile=(BusinessAccountSchema, None),
    )
):
    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[
                FieldAttribute(fields=["profile"], method="get_profile"),
            ],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class ApiKeySchema(BaseModel):
    key: str


class ApiKeyStatusSchema(BaseModel):
    enabled: bool


class ResetPasswordRequestSchema(BaseModel):
    phone: str

    _phone_validator = validator("phone", allow_reuse=True)(validate_phone_number)


class ResetPasswordSchema(BaseModel):
    id: str
    new_password: str
    sec_code: str

    _password_validator = validator("new_password", allow_reuse=True)(validate_password)


class ChangePasswordSchema(BaseModel):
    old_password: str
    new_password: str
    sec_code: str

    _password_validator = validator("new_password", allow_reuse=True)(validate_password)


class SendOtpSchema(BaseModel):
    phone: Optional[str]
    email: Optional[EmailStr]

    _phone_validator = validator("phone", allow_reuse=True)(validate_phone_number)


class ConfirmOtpSchema(BaseModel):
    id: uuid.UUID
    otp_code: str


class ConfirmOtpResponseSchema(BaseModel):
    id: uuid.UUID
    sec_code: str

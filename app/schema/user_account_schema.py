import uuid
from datetime import date, datetime
from typing import Optional, Union

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from typing_extensions import Annotated

from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import validate_password, validate_phone_number

from .role_schema import AccountRoleSchema


class IndividualProfileSchema(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: Union[date, None] = None
    address: Union[dict, None] = None

    class Config:
        from_attributes = True


class UserAccountSchema(BaseModel):
    id: uuid.UUID
    email: EmailStr
    phone: str
    avatar_id: Optional[str]
    auth_provider_id: Optional[uuid.UUID]
    is_email_verified: bool
    is_phone_verified: bool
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
    account_role: Union[AccountRoleSchema, None]

    class Config:
        from_attributes = True


class UserAccountIdSchema(BaseModel):
    id: uuid.UUID


class AuthTokenSchema(BaseModel):
    id: uuid.UUID
    access_token: str
    refresh_token: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str
    id: str


class ApiKeySchema(BaseModel):
    key: str


class ApiKeyStatusSchema(BaseModel):
    enabled: bool


class ResetPasswordSchema(BaseModel):
    id: str
    new_password: Annotated[str, BeforeValidator(validate_password)]
    sec_code: str


class ChangePasswordSchema(BaseModel):
    old_password: str
    new_password: Annotated[str, BeforeValidator(validate_password)]
    sec_code: str


class SendOtpSchema(BaseModel):
    phone: Annotated[str, BeforeValidator(validate_phone_number)] = None
    email: EmailStr = None


class ConfirmOtpSchema(BaseModel):
    id: uuid.UUID
    otp_code: str


class ConfirmOtpResponseSchema(BaseModel):
    id: uuid.UUID
    sec_code: str

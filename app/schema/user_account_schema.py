import uuid
from datetime import datetime
from typing import Optional, Union

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from quantum_notify_auth.constants import AccountStatusEnum, AccountTypeEnum
from quantum_notify_auth.utils import validate_format_phone, validate_password
from typing_extensions import Annotated

from .business_account_schema import BusinessSchema
from .role_schema import RoleSchema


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
    business: Union[BusinessSchema, None]
    role: Union[RoleSchema, None]
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        from_attributes = True


class UserAccountIdSchema(BaseModel):
    id: uuid.UUID


class UserAuthTokenSchema(BaseModel):
    id: uuid.UUID
    access_token: str
    refresh_token: str


class UserRefreshTokenSchema(BaseModel):
    refresh_token: str
    id: str


class UserApiKeySchema(BaseModel):
    key: str


class UserApiKeyStatusSchema(BaseModel):
    enabled: bool


class UserResetPasswordSchema(BaseModel):
    id: str
    new_password: Annotated[str, BeforeValidator(validate_password)]
    sec_code: str


class UserChangePasswordSchema(BaseModel):
    old_password: str
    new_password: Annotated[str, BeforeValidator(validate_password)]
    sec_code: str


class UserSendOtpSchema(BaseModel):
    phone: Annotated[str, BeforeValidator(validate_format_phone)] = None
    email: EmailStr = None


class UserConfirmOtpSchema(BaseModel):
    id: uuid.UUID
    otp_code: str


class UserConfirmOtpResponseSchema(BaseModel):
    id: uuid.UUID
    sec_code: str

import uuid
from datetime import date, datetime
from typing import Optional, Union

from pydantic import BaseModel, EmailStr, validator

from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import validate_password, validate_phone_number

from .admin_account_schema import AdminProfileSchema
from .role_schema import AccountRoleSchema


class IndividualProfileSchema(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date = None
    address: dict = None

    class Config:
        orm_mode = True


class BusinessProfileSchema(BaseModel):
    bus_name: str
    bus_category: str = None
    bus_address: str = None

    class Config:
        orm_mode = True


class UserAccountSchema(BaseModel):
    id: uuid.UUID
    email: EmailStr
    phone: str
    avatar_id: Optional[str]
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
    profile_individual: Union[IndividualProfileSchema, None]
    profile_business: Union[BusinessProfileSchema, None]
    account_role: Union[AccountRoleSchema, None]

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


class IndividualProfileUpdateSchema(BaseModel):
    first_name: str = None
    last_name: str = None
    date_of_birth: date = None
    address: dict = None


class IndividualRegistrationSchema(AccountRegistrationSchema, IndividualProfileSchema):
    pass


class BusinessRegistrationSchema(AccountRegistrationSchema, BusinessProfileSchema):
    pass


class BusinessProfileUpdateSchema(BaseModel):
    bus_name: str = None
    bus_category: str = None
    bus_address: str = None


class RefreshTokenSchema(BaseModel):
    refresh_token: str
    id: str


class AdminAccountSchema(UserAccountSchema):
    profile_admin: Union[AdminProfileSchema, None]

    class Config:
        fields = {
            field: {"exclude": True}
            for field in ["profile_individual", "profile_business"]
        }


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

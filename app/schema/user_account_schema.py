import uuid
from datetime import date, datetime
from typing import List, Optional, Union

from pydantic import BaseModel, EmailStr, root_validator, validator

from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import validate_password, validate_phone_number

from .admin_account_schema import AdminProfileSchema
from .dynamic_schema import FieldAttribute, inject_new_fields, new_fields
from .plan_subscription_schema import PlanSubscriptionSchema
from .role_schema import RoleSchema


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


class IndividualProfileSchema(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date = None
    address: dict = None

    class Config:
        orm_mode = True


class IndividualProfileUpdateSchema(BaseModel):
    first_name: str = None
    last_name: str = None
    date_of_birth: date = None
    address: dict = None


class IndividualRegistrationSchema(AccountRegistrationSchema, IndividualProfileSchema):
    ...


class BusinessProfileSchema(BaseModel):
    bus_name: str
    bus_category: str = None
    bus_address: str = None

    class Config:
        orm_mode = True


class BusinessRegistrationSchema(AccountRegistrationSchema, BusinessProfileSchema):
    ...


class BusinessProfileUpdateSchema(BaseModel):
    bus_name: str = None
    bus_category: str = None
    bus_address: str = None


class RefreshTokenSchema(BaseModel):
    refresh_token: str
    id: str


class IndividualAccountSchema(UserAccountSchema):
    profile: Optional[IndividualProfileSchema]

    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[
                FieldAttribute(fields=["profile"], method="get_profile"),
            ],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class BusinessAccountSchema(UserAccountSchema):
    profile: Optional[BusinessProfileSchema]

    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[
                FieldAttribute(fields=["profile"], method="get_profile"),
            ],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class AdminAccountSchema(UserAccountSchema):
    profile: Optional[AdminProfileSchema]

    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[FieldAttribute(fields=["profile"], method="get_profile")],
        )
        return inject_new_fields(fields=fields, orm_object=values)


class AccountDetailSchema(UserAccountSchema):
    profile: Union[
        IndividualProfileSchema, BusinessProfileSchema, AdminProfileSchema, None
    ]
    role: List[RoleSchema]
    subscription: Optional[PlanSubscriptionSchema]

    @root_validator(pre=True)
    def additional_fields(cls, values):  # noqa
        fields = new_fields(
            orm_object=values,
            field_attr=[
                FieldAttribute(fields=["profile"], method="get_profile"),
                FieldAttribute(fields=["role"], method="get_account_roles"),
                FieldAttribute(fields=["subscription"], method="get_subscription"),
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

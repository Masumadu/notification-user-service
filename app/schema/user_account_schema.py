from typing import List
from uuid import UUID

from pydantic import BaseModel

from app.enums import AccountStatusEnum


class AccountRegistration(BaseModel):
    id: UUID
    email: str
    phone: str
    avatar: str
    status: AccountStatusEnum
    auth_provider_id: str
    is_verified: str
    last_login: str
    comment: str
    type: str
    created_at: str
    updated_by: str
    updated_at: str
    is_deleted: str
    deleted_by: str
    deleted_at: str


class AccountsDetails(BaseModel):
    data: List[AccountRegistration]
    count: int


class UserRegistrationPayload(BaseModel):
    phone: str
    email: str
    password: str


class UserLoginPayload(BaseModel):
    phone: str
    password: str


class UserLoginResponse(BaseModel):
    id: UUID
    access_token: str
    refresh_token: str


class SendOTPPayload(BaseModel):
    user_id: UUID
    phone_number: str


class SendOTPResponse(BaseModel):
    otp: str


class OTPConfirmationPayload(BaseModel):
    id: str
    otp_code: str


class OTPConfirmationResponse(BaseModel):
    id: str
    sec_token: str


class IndividualProfileSetupPayload(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str
    address: str


class IndividualProfileSetupResponse(BaseModel):
    id: str
    user_id: str
    first_name: str
    last_name: str
    date_of_birth: str
    address: str
    created_by: str
    created_at: str
    updated_by: str
    updated_at: str


class ResetPasswordPayload(BaseModel):
    id: str
    password: str
    sec_token: str


class ResetPasswordRequestResponse(BaseModel):
    id: str


class ResetPasswordResponse(BaseModel):
    id: str


class ResetRequestResponse(BaseModel):
    id: str


class BusinessProfileSetupPayload(BaseModel):
    bus_name: str
    bus_phone: str
    bus_email: str
    bus_category: str
    bus_address: str
    bus_cert: str


class BusinessProfileSetupResponse(BaseModel):
    id: str
    user_id: str
    bus_name: str
    bus_phone: str
    bus_email: str
    bus_category: str
    bus_address: str
    bus_cert: str
    created_by: str
    created_at: str
    updated_by: str
    updated_at: str


class APIKeyResponse(BaseModel):
    api_key: str


class APIKeyGenerateRequest(BaseModel):
    pass


class APIKeyToggleStatusResponse(BaseModel):
    api_key_status: str


class APIKeyToggleStatusRequest(BaseModel):
    pass


class ChangePasswordRequestResponse(BaseModel):
    id: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
    sec_token: str


class ResetPasswordRequest(BaseModel):
    id: str
    password: str
    sec_token: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str
    id: str


class RefreshTokenResponse(BaseModel):
    id: str
    access_token: str
    refresh_token: str


class VerificationResponse(BaseModel):
    id: str

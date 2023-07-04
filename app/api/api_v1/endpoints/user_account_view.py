import uuid
from typing import Dict

import pinject
from fastapi import APIRouter, status

from app.controllers import UserAccountController
from app.repositories import (
    AccountOtpRepository,
    BusinessAccountRepository,
    IndividualAccountRepository,
    UserAccountRepository,
)
from app.schema.user_account_schema import (
    AccountLoginSchema,
    AccountRegistrationSchema,
    APIKeyResponse,
    APIKeyToggleStatusResponse,
    AuthTokenSchema,
    BusinessProfileSetupPayload,
    BusinessProfileSetupResponse,
    ChangePasswordRequest,
    ChangePasswordRequestResponse,
    ConfirmOtpSchema,
    IndividualProfileSetupPayload,
    IndividualProfileSetupResponse,
    OTPConfirmationResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    ResetPasswordPayload,
    ResetPasswordRequest,
    ResetPasswordRequestResponse,
    ResetPasswordResponse,
    SendOtpSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.utils import query_responses

account_router = APIRouter()
account_base_url = "/api/v1/users"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        UserAccountController,
        UserAccountRepository,
        AccountOtpRepository,
        IndividualAccountRepository,
        BusinessAccountRepository,
    ],
)
user_account_controller: UserAccountController = obj_graph.provide(UserAccountController)


@account_router.get("", responses=query_responses)
def get_all_accounts():
    result = {"status": "success"}
    return result


@account_router.get("/{user_id}", responses=query_responses)
def get_user_account(user_id: uuid.UUID) -> UserAccountSchema:
    result = user_account_controller.get_account(str(user_id))

    return result


@account_router.post(
    "/register",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_user(payload: AccountRegistrationSchema) -> UserAccountSchema:
    result = user_account_controller.register_user(payload.dict())
    return result


@account_router.post(
    "/verify/{token}", response_model=UserAccountIdSchema, responses=query_responses
)
def verify_account(token: str) -> dict:
    result = user_account_controller.verify_account(token)

    return result


@account_router.post("/profile/individual", responses=query_responses)
def setup_individual_profile(
    payload: IndividualProfileSetupPayload,
) -> IndividualProfileSetupResponse:
    result = user_account_controller.setup_individual_profile(payload.dict())

    return result


@account_router.post("/profile/business", responses=query_responses)
def setup_business_profile(
    payload: BusinessProfileSetupPayload,
) -> BusinessProfileSetupResponse:
    result = user_account_controller.setup_business_profile(payload.dict())

    return result


@account_router.post("/login", response_model=AuthTokenSchema, responses=query_responses)
def login_user(payload: AccountLoginSchema) -> dict:
    result = user_account_controller.login_user(payload.dict())

    return result


@account_router.post("/refresh-token", responses=query_responses)
def refresh_access_token(payload: RefreshTokenRequest) -> RefreshTokenResponse:
    result = user_account_controller.refresh_access_token(payload.dict())

    return result


@account_router.get("/profile", responses=query_responses)
def get_profile() -> UserAccountSchema:
    result = user_account_controller.get_profile()

    return result


@account_router.get("/api-keyapi-key", responses=query_responses)
def generate_api_key() -> APIKeyResponse:
    result = user_account_controller.generate_api_key()

    return result


@account_router.get("/api-key/toggle-status", responses=query_responses)
def toggle_api_key_status() -> APIKeyToggleStatusResponse:
    result = user_account_controller.toggle_api_key_status()

    return result


@account_router.get("/password/reset-request", responses=query_responses)
def reset_password_request(
    payload: ResetPasswordRequest,
) -> ResetPasswordRequestResponse:
    result = user_account_controller.reset_password_request()

    return result


@account_router.post("/password/reset", responses=query_responses)
def reset_password(payload: ResetPasswordPayload) -> ResetPasswordResponse:
    """
    Reset the password for a user.

    :param payload: The password reset payload.
    :type payload: ResetPasswordPayload

    :return: The password reset response containing the user ID.
    :rtype: ResetPasswordResponse
    """

    result = user_account_controller.reset_password()

    return result


@account_router.get("/password/change-request", responses=query_responses)
def change_password_request(
    payload: ChangePasswordRequest,
) -> ChangePasswordRequestResponse:
    result = user_account_controller.change_password_request()

    return result


@account_router.post("/password/change", responses=query_responses)
def change_password() -> Dict:
    result = user_account_controller.change_password()

    return result


@account_router.delete("/", responses=query_responses)
def deactivate_account():
    user_account_controller.deactivate_account()

    return None


@account_router.post(
    "/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def one_time_password(payload: SendOtpSchema) -> dict:
    result = user_account_controller.send_one_time_password(payload.dict())

    return result


@account_router.post(
    "/otp/confirm", response_model=OTPConfirmationResponse, responses=query_responses
)
def confirm_one_time_password(payload: ConfirmOtpSchema) -> dict:
    result = user_account_controller.confirm_one_time_password(payload.dict())

    return result

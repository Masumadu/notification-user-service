import uuid
from typing import Dict

import pinject
from fastapi import APIRouter, Depends, Request, status

from app.controllers import UserAccountController
from app.repositories import (
    BusinessAccountRepository,
    IndividualAccountRepository,
    UserAccountRepository,
)
from app.schema.user_account_schema import (
    AccountLoginSchema,
    AccountRegistrationSchema,
    ApiKeySchema,
    ApiKeyStatusSchema,
    AuthTokenSchema,
    BusinessAccountSchema,
    BusinessProfileSchema,
    ChangePasswordSchema,
    ConfirmOtpResponseSchema,
    ConfirmOtpSchema,
    IndividualAccountSchema,
    IndividualProfileSchema,
    RefreshTokenSchema,
    ResetPasswordRequestSchema,
    ResetPasswordSchema,
    SendOtpSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.services import KeycloakAuthService, RedisService
from app.utils import Page, Params, query_responses

account_router = APIRouter()
account_base_url = "/api/v1/users"
current_user = {"id": "4a557951-4daf-417c-b755-71242ee86ef5"}


obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        UserAccountController,
        UserAccountRepository,
        IndividualAccountRepository,
        BusinessAccountRepository,
        RedisService,
        KeycloakAuthService,
    ],
)
user_account_controller: UserAccountController = obj_graph.provide(UserAccountController)


@account_router.get(
    "", response_model=Page[UserAccountSchema], responses=query_responses
)
def get_all_accounts(pagination: Params = Depends()):  # noqa
    result = user_account_controller.get_all_accounts(pagination=pagination)
    return result


@account_router.get("/{user_id}", responses=query_responses)
def get_user_account(user_id: uuid.UUID) -> UserAccountSchema:
    result = user_account_controller.get_account(obj_id=str(user_id))
    return result


@account_router.post(
    "/register",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_user(
    payload: AccountRegistrationSchema, request: Request
) -> UserAccountSchema:
    result = user_account_controller.register_user(
        obj_data=payload.dict(), request=request
    )
    return result


@account_router.get(
    "/verify/{token}", response_model=UserAccountIdSchema, responses=query_responses
)
def verify_account(token: str) -> dict:
    result = user_account_controller.verify_account(token=token)
    return result


@account_router.post(
    "/profile/individual", response_model=UserAccountIdSchema, responses=query_responses
)
def setup_individual_profile(payload: IndividualAccountSchema) -> dict:
    result = user_account_controller.setup_individual_profile(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.post(
    "/profile/business", response_model=UserAccountIdSchema, responses=query_responses
)
def setup_business_profile(payload: BusinessAccountSchema) -> dict:
    result = user_account_controller.setup_business_profile(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.post("/login", response_model=AuthTokenSchema, responses=query_responses)
def login_user(payload: AccountLoginSchema) -> dict:
    result = user_account_controller.login_user(obj_data=payload.dict())
    return result


@account_router.post(
    "/refresh-token", response_model=AuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: RefreshTokenSchema) -> dict:
    result = user_account_controller.refresh_access_token(obj_data=payload.dict())
    return result


@account_router.get(
    "/profile/individual",
    response_model=IndividualProfileSchema,
    responses=query_responses,
)
def individual_account_profile() -> IndividualProfileSchema:
    result = user_account_controller.individual_account_profile(auth_user=current_user)
    return result


@account_router.get(
    "/profile/business", response_model=BusinessProfileSchema, responses=query_responses
)
def business_account_profile() -> BusinessProfileSchema:
    result = user_account_controller.business_account_profile(auth_user=current_user)
    return result


@account_router.get(
    "/api-key/generate", response_model=ApiKeySchema, responses=query_responses
)
def generate_api_key() -> dict:
    result = user_account_controller.generate_api_key(auth_user=current_user)
    return result


@account_router.get(
    "/api-key/toggle-status",
    response_model=ApiKeyStatusSchema,
    responses=query_responses,
)
def toggle_api_key_status() -> dict:
    result = user_account_controller.toggle_api_key_status(auth_user=current_user)
    return result


@account_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(payload: ResetPasswordRequestSchema) -> dict:
    result = user_account_controller.reset_password_request(obj_data=payload.dict())
    return result


@account_router.post(
    "/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_password(payload: ResetPasswordSchema) -> dict:
    result = user_account_controller.reset_password(obj_data=payload.dict())
    return result


@account_router.get(
    "/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def change_password_request() -> dict:
    result = user_account_controller.change_password_request(auth_user=current_user)
    return result


@account_router.post(
    "/password/change", response_model=UserAccountIdSchema, responses=query_responses
)
def change_password(payload: ChangePasswordSchema) -> Dict:
    result = user_account_controller.change_password(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.delete(
    "", status_code=status.HTTP_204_NO_CONTENT, responses=query_responses
)
def deactivate_account() -> None:
    user_account_controller.deactivate_account(auth_user=current_user)
    return None


@account_router.post(
    "/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: SendOtpSchema) -> dict:
    result = user_account_controller.send_one_time_password(obj_data=payload.dict())
    return result


@account_router.post(
    "/otp/confirm", response_model=ConfirmOtpResponseSchema, responses=query_responses
)
def confirm_one_time_password(payload: ConfirmOtpSchema) -> dict:
    result = user_account_controller.confirm_one_time_password(obj_data=payload.dict())
    return result

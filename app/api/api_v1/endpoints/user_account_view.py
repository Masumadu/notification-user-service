import os
import uuid

import pinject
from fastapi import APIRouter, Depends, Request, UploadFile, status
from fastapi.responses import HTMLResponse
from fastapi_pagination import Page, Params

from app.controllers import UserAccountController
from app.enums import AccountRoleEnum
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema.user_account_schema import (  # AccountDetailSchema,
    AccountLoginSchema,
    ApiKeySchema,
    ApiKeyStatusSchema,
    AuthTokenSchema,
    BusinessProfileSchema,
    BusinessProfileUpdateSchema,
    BusinessRegistrationSchema,
    ChangePasswordSchema,
    ConfirmOtpResponseSchema,
    ConfirmOtpSchema,
    IndividualProfileSchema,
    IndividualProfileUpdateSchema,
    IndividualRegistrationSchema,
    RefreshTokenSchema,
    ResetPasswordRequestSchema,
    ResetPasswordSchema,
    SendOtpSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import KeycloakJwtAuthentication, query_responses

account_router = APIRouter()
account_base_url = "/user/api/v1/users"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        UserAccountController,
        UserAccountRepository,
        IndividualAccountRepository,
        BusinessAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
user_account_controller: UserAccountController = obj_graph.provide(UserAccountController)


@account_router.get(
    "", response_model=Page[UserAccountSchema], responses=query_responses
)
def get_all_accounts(
    pagination: Params = Depends(),  # noqa
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[AccountRoleEnum.super_admin.value, AccountRoleEnum.admin.value]
        )
    ),
):
    return user_account_controller.get_all_accounts(page_params=pagination)


@account_router.get(
    "/{user_id}", response_model=UserAccountSchema, responses=query_responses
)
def get_user_account(
    user_id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[
                AccountRoleEnum.super_admin.value,
                AccountRoleEnum.admin.value,
                AccountRoleEnum.user.value,
            ]
        )
    ),
):
    return user_account_controller.get_account(obj_id=str(user_id))


@account_router.post(
    "/individual",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_individual(payload: IndividualRegistrationSchema, request: Request):
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return user_account_controller.register_individual(
        obj_data=payload.dict(), verification_url=f"{host_uri}/api/v1/users/verify"
    )


@account_router.post(
    "/business",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_business(payload: BusinessRegistrationSchema, request: Request):
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return user_account_controller.register_business(
        obj_data=payload.dict(), verification_url=f"{host_uri}/api/v1/users/verify"
    )


@account_router.get("/verify/{token}", responses=query_responses)
def verify_account(token: str) -> HTMLResponse:
    result = user_account_controller.verify_account(token=token)
    return HTMLResponse(content=result, status_code=200)


@account_router.get(
    "/verification/resend", response_model=UserAccountSchema, responses=query_responses
)
def send_verification_link(
    request: Request,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return user_account_controller.send_verification_link(
        auth_user=current_user, verification_url=f"{host_uri}/api/v1/users/verify"
    )


@account_router.patch(
    "/profile/individual",
    response_model=IndividualProfileSchema,
    responses=query_responses,
)
def update_individual_profile(
    payload: IndividualProfileUpdateSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.update_individual_profile(
        auth_user=current_user, obj_data=payload.dict()
    )


@account_router.patch(
    "/profile/business", response_model=BusinessProfileSchema, responses=query_responses
)
def update_business_profile(
    payload: BusinessProfileUpdateSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.update_business_profile(
        auth_user=current_user, obj_data=payload.dict()
    )


@account_router.post(
    "/profile/avatar", response_model=UserAccountSchema, responses=query_responses
)
def setup_profile_avatar(
    file: UploadFile,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.setup_profile_avatar(
        auth_user=current_user, file=file
    )


@account_router.post("/login", response_model=AuthTokenSchema, responses=query_responses)
def login_user(payload: AccountLoginSchema) -> dict:
    return user_account_controller.login_user(obj_data=payload.dict())


@account_router.post(
    "/refresh-token", response_model=AuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: RefreshTokenSchema) -> dict:
    return user_account_controller.refresh_access_token(obj_data=payload.dict())


@account_router.get(
    "/individual/account",
    response_model=UserAccountSchema,
    responses=query_responses,
)
def individual_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.individual_account_profile(auth_user=current_user)


@account_router.get(
    "/business/account", response_model=UserAccountSchema, responses=query_responses
)
def business_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> BusinessProfileSchema:
    return user_account_controller.business_account_profile(auth_user=current_user)


@account_router.get(
    "/api-key/generate", response_model=ApiKeySchema, responses=query_responses
)
def generate_api_key(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    return user_account_controller.generate_api_key(auth_user=current_user)


@account_router.get(
    "/api-key/account/{api_key}",
    response_model=UserAccountSchema,
    responses=query_responses,
)
def get_account_by_apikey(api_key):  # noqa
    return user_account_controller.get_account_by_api_key(api_key=api_key)


@account_router.get(
    "/api-key/toggle-status",
    response_model=ApiKeyStatusSchema,
    responses=query_responses,
)
def toggle_api_key_status(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.toggle_api_key_status(auth_user=current_user)


@account_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(payload: ResetPasswordRequestSchema) -> dict:
    return user_account_controller.reset_password_request(obj_data=payload.dict())


@account_router.post(
    "/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_password(payload: ResetPasswordSchema) -> dict:
    return user_account_controller.reset_password(obj_data=payload.dict())


@account_router.get(
    "/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def change_password_request(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.change_password_request(auth_user=current_user)


@account_router.post(
    "/password/change", response_model=UserAccountIdSchema, responses=query_responses
)
def change_password(
    payload: ChangePasswordSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    return user_account_controller.change_password(
        auth_user=current_user, obj_data=payload.dict()
    )


@account_router.delete(
    "", status_code=status.HTTP_204_NO_CONTENT, responses=query_responses
)
def deactivate_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[
                AccountRoleEnum.user.value,
                AccountRoleEnum.admin.value,
                AccountRoleEnum.super_admin.value,
            ]
        )
    ),  # noqa
):
    return user_account_controller.deactivate_account(auth_user=current_user)


@account_router.post(
    "/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: SendOtpSchema):
    return user_account_controller.send_one_time_password(obj_data=payload.dict())


@account_router.post(
    "/otp/confirm", response_model=ConfirmOtpResponseSchema, responses=query_responses
)
def confirm_one_time_password(payload: ConfirmOtpSchema):
    return user_account_controller.confirm_one_time_password(obj_data=payload.dict())

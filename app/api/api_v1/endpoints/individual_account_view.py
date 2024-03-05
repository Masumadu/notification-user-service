import os
import uuid
from config import settings
import pinject
from fastapi import APIRouter, Depends, Request, UploadFile, status
from fastapi.responses import HTMLResponse
from fastapi_pagination import Page, Params
from quantum_notify_auth.authentication import JwtAuthentication

from app.controllers import IndividualAccountController
from app.enums import AccountRoleEnum, AccountTypeEnum
from app.repositories import (
    AccountRoleRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema import (
    IndividualRegistrationSchema,
    IndividualSchema,
    IndividualProfileUpdateSchema,
    IndividualLoginSchema,
    IndividualPasswordResetRequestSchema,
    UserAccountIdSchema,
    UserAccountSchema,
    UserAuthTokenSchema,
    UserRefreshTokenSchema,
    UserApiKeySchema,
    UserApiKeyStatusSchema,
    UserSendOtpSchema,
    UserConfirmOtpSchema,
    UserResetPasswordSchema,
    UserChangePasswordSchema,
    UserConfirmOtpResponseSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses

individual_account_router = APIRouter()
individual_account_base_url = "/user/api/v1/account/individual"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        IndividualAccountController,
        UserAccountRepository,
        IndividualAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
individual_account_controller: IndividualAccountController = obj_graph.provide(
    IndividualAccountController
)


@individual_account_router.get(
    "",
    response_model=Page[UserAccountSchema],
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def get_all_accounts(pagination: Params = Depends()):  # noqa
    return individual_account_controller.get_all_accounts(page_params=pagination)


@individual_account_router.get(
    "/{account_id}",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
    ],
)
def get_account(account_id: uuid.UUID):
    return individual_account_controller.get_account(obj_id=str(account_id))


@individual_account_router.post(
    "",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_account(payload: IndividualRegistrationSchema, request: Request):
    host_uri = settings.host_uri or f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    return individual_account_controller.register_account(
        obj_data=payload.model_dump(),
        verification_url=f"{host_uri}/user/api/v1/users/verify/email",
    )


@individual_account_router.get("/verify/email", responses=query_responses)
def verify_email(token: str) -> HTMLResponse:
    result = individual_account_controller.verify_email(token=token)
    return HTMLResponse(content=result, status_code=200)


@individual_account_router.get(
    "/verify/phone", response_model=UserAccountIdSchema, responses=query_responses
)
def verify_phone(phone: str, otp: str):
    return individual_account_controller.verify_phone(phone=phone, otp=otp)


@individual_account_router.get(
    "/verify/email/resend",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def resend_email_verification(request: Request):
    host_uri = settings.host_uri or f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    return individual_account_controller.send_verification_link(
        auth_user=request.state.jwt_payload,
        verification_url=f"{host_uri}/user/api/v1/account/individual/verify/email",
    )


@individual_account_router.patch(
    "/profile",
    response_model=IndividualSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def update_profile(payload: IndividualProfileUpdateSchema, request: Request):
    return individual_account_controller.update_profile(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@individual_account_router.patch(
    "/profile/avatar",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def update_avatar(file: UploadFile, request: Request):
    return individual_account_controller.setup_avatar(
        auth_user=request.state.jwt_payload, file=file
    )


@individual_account_router.post(
    "/login", response_model=UserAuthTokenSchema, responses=query_responses
)
def account_login(payload: IndividualLoginSchema):
    return individual_account_controller.account_login(obj_data=payload.model_dump())


@individual_account_router.post(
    "/refresh-token", response_model=UserAuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: UserRefreshTokenSchema):
    return individual_account_controller.refresh_access_token(obj_data=payload.model_dump())


@individual_account_router.get(
    "/profile/info",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def account_profile(request: Request):
    return individual_account_controller.account_profile(
        auth_user=request.state.jwt_payload
    )


@individual_account_router.get(
    "/api-key/generate",
    response_model=UserApiKeySchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def generate_api_key(request: Request) -> dict:
    return individual_account_controller.generate_api_key(
        auth_user=request.state.jwt_payload
    )


@individual_account_router.get(
    "/api-key/{api_key}/info",
    response_model=UserAccountSchema,
    responses=query_responses,
)
def get_account_by_apikey(api_key):  # noqa
    return individual_account_controller.get_account_by_api_key(api_key=api_key)


@individual_account_router.get(
    "/api-key/toggle-status",
    response_model=UserApiKeyStatusSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def toggle_api_key_status(request: Request):
    return individual_account_controller.toggle_api_key_status(
        auth_user=request.state.jwt_payload
    )


@individual_account_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(payload: IndividualPasswordResetRequestSchema) -> dict:
    return individual_account_controller.reset_password_request(
        obj_data=payload.model_dump()
    )


@individual_account_router.post(
    "/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_password(payload: UserResetPasswordSchema) -> dict:
    return individual_account_controller.reset_password(obj_data=payload.model_dump())


@individual_account_router.get(
    "/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def change_password_request(request: Request):
    return individual_account_controller.change_password_request(
        auth_user=request.state.jwt_payload
    )


@individual_account_router.post(
    "/password/change",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.user.value])),
    ],
)
def change_password(payload: UserChangePasswordSchema, request: Request):
    return individual_account_controller.change_password(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@individual_account_router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.user.value,
                    AccountRoleEnum.admin.value,
                    AccountRoleEnum.super_admin.value,
                ]
            )
        ),
    ],
)
def deactivate_account(request: Request):
    return individual_account_controller.deactivate_account(
        auth_user=request.state.jwt_payload
    )


@individual_account_router.post(
    "/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: UserSendOtpSchema):
    return individual_account_controller.send_one_time_password(obj_data=payload.model_dump())


@individual_account_router.post(
    "/otp/confirm", response_model=UserConfirmOtpResponseSchema, responses=query_responses
)
def confirm_one_time_password(payload: UserConfirmOtpSchema):
    return individual_account_controller.confirm_one_time_password(
        obj_data=payload.model_dump()
    )

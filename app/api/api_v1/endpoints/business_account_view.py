import os
import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import HTMLResponse
from fastapi_pagination import Page, Params
from quantum_notify_auth.authentication import JwtAuthentication

from app.controllers import BusinessAccountController
from app.enums import AccountRoleEnum, AccountTypeEnum
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    BusinessUserRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema import (
    ApiKeySchema,
    ApiKeyStatusSchema,
    AuthTokenSchema,
    BusinessRegistrationApprovalSchema,
    BusinessRegistrationSchema,
    BusinessSchema,
    BusinessUserAccountSchema,
    BusinessUserLoginSchema,
    BusinessUserPasswordResetRequestSchema,
    BusinessUserResetTemporalPasswordSchema,
    BusinessUserSchema,
    ChangePasswordSchema,
    ConfirmOtpResponseSchema,
    ConfirmOtpSchema,
    RefreshTokenSchema,
    ResetPasswordSchema,
    SendOtpSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses

business_account_router = APIRouter()
business_account_base_url = "/user/api/v1/account/business"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        BusinessAccountController,
        UserAccountRepository,
        IndividualAccountRepository,
        BusinessAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        BusinessUserRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
business_account_controller: BusinessAccountController = obj_graph.provide(
    BusinessAccountController
)


@business_account_router.get(
    "",
    response_model=Page[BusinessSchema],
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
def get_business_accounts(
    account_id: uuid.UUID = None, pagination: Params = Depends()  # noqa
):
    return business_account_controller.get_business_accounts(
        page_params=pagination, account_id=str(account_id) if account_id else None
    )


@business_account_router.get(
    "/users",
    response_model=Page[BusinessUserSchema],
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def get_business_users(
    request: Request, user_id: uuid.UUID = None, pagination: Params = Depends()  # noqa
):
    return business_account_controller.get_business_users(
        auth_user=request.state.jwt_payload,
        page_params=pagination,
        user_id=str(user_id) if user_id else None,
    )


# @business_account_router.get(
#     "/user/{account_id}",
#     response_model=BusinessUserSchema,
#     responses=query_responses,
#     dependencies=[
#         Depends(JwtAuthentication(raise_exception=True)),
#         Depends(
#             AuthorizeRequest(
#                 allowed_roles=[AccountRoleEnum.admin.value],
#                 allowed_accounts=[AccountTypeEnum.business.value]
#             )
#         ),
#     ],
# )
# def get_business_user(request: Request, account_id: uuid.UUID):
#     return business_account_controller.get_account(
#         auth_user=request.state.jwt_payload, account_id=str(account_id)
#     )


@business_account_router.post(
    "/registration",
    response_model=BusinessRegistrationSchema,
    status_code=status.HTTP_201_CREATED,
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
def register_business(payload: BusinessRegistrationSchema, request: Request):
    return business_account_controller.register_business(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
    )


@business_account_router.post(
    "/registration/request",
    response_model=BusinessRegistrationSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def request_business_registration(payload: BusinessRegistrationSchema):
    return business_account_controller.register_business(obj_data=payload.model_dump())


@business_account_router.patch(
    "/registration/approval",
    response_model=BusinessRegistrationSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def business_registration_approval(
    payload: BusinessRegistrationApprovalSchema, request: Request
):
    return business_account_controller.business_registration_approval(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
    )


@business_account_router.post(
    "/admin",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def create_admin_account(payload: BusinessUserAccountSchema, request: Request):
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return business_account_controller.create_business_admin_account(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
        verification_url=f"{host_uri}/user/api/v1/account/business/user/verify-email",
    )


@business_account_router.post(
    "/user",
    response_model=BusinessUserSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def create_user_account(payload: BusinessUserAccountSchema, request: Request):
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return business_account_controller.create_business_user_account(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
        verification_url=f"{host_uri}/user/api/v1/account/business/user/verify-email",
    )


@business_account_router.get("/user/verify-email", responses=query_responses)
def verify_email(token: str) -> HTMLResponse:
    result = business_account_controller.verify_email(token=token)
    return HTMLResponse(content=result, status_code=200)


@business_account_router.get(
    "/user/verify-phone", response_model=UserAccountIdSchema, responses=query_responses
)
def verify_phone(phone: str, otp: str):
    return business_account_controller.verify_phone(phone=phone, otp=otp)


@business_account_router.post(
    "/user/login", response_model=AuthTokenSchema, responses=query_responses
)
def account_login(payload: BusinessUserLoginSchema):
    return business_account_controller.account_login(obj_data=payload.model_dump())


@business_account_router.post(
    "/user/refresh-token", response_model=AuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: RefreshTokenSchema):
    return business_account_controller.refresh_access_token(
        obj_data=payload.model_dump()
    )


@business_account_router.get(
    "/user",
    response_model=BusinessUserSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.user.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def user_profile(request: Request):
    return business_account_controller.business_user_profile(
        auth_user=request.state.jwt_payload
    )


@business_account_router.get(
    "/admin",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def admin_profile(request: Request):
    return business_account_controller.business_admin_profile(
        auth_user=request.state.jwt_payload
    )


@business_account_router.patch(
    "/user/apikey/generate",
    response_model=ApiKeySchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def generate_api_key(request: Request) -> dict:
    return business_account_controller.generate_api_key(
        auth_user=request.state.jwt_payload
    )


@business_account_router.get(
    "/user/apikey/{api_key}",
    response_model=UserAccountSchema,
    responses=query_responses,
)
def get_account_by_apikey(api_key: str):
    return business_account_controller.get_account_by_api_key(api_key=api_key)


@business_account_router.patch(
    "/user/apikey/toggle-status",
    response_model=ApiKeyStatusSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def toggle_api_key_status(request: Request):
    return business_account_controller.toggle_api_key_status(
        auth_user=request.state.jwt_payload
    )


@business_account_router.post(
    "/user/password/reset-temporal",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_temporal_password(payload: BusinessUserResetTemporalPasswordSchema) -> dict:
    return business_account_controller.reset_temporal_password(
        obj_data=payload.model_dump()
    )


@business_account_router.post(
    "/user/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(payload: BusinessUserPasswordResetRequestSchema):
    return business_account_controller.reset_password_request(
        obj_data=payload.model_dump()
    )


@business_account_router.post(
    "/user/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_password(payload: ResetPasswordSchema) -> dict:
    return business_account_controller.reset_password(obj_data=payload.model_dump())


@business_account_router.get(
    "/user/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_accounts=[AccountTypeEnum.business.value])),
    ],
)
def change_password_request(request: Request):
    return business_account_controller.change_password_request(
        auth_user=request.state.jwt_payload
    )


@business_account_router.post(
    "/user/password/change",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(AuthorizeRequest(allowed_accounts=[AccountTypeEnum.business.value])),
    ],
)
def change_password(payload: ChangePasswordSchema, request: Request):
    return business_account_controller.change_password(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@business_account_router.delete(
    "/user/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.admin.value],
                allowed_accounts=[AccountTypeEnum.business.value],
            )
        ),
    ],
)
def deactivate_user_account(request: Request, user_id: uuid.UUID):
    return business_account_controller.deactivate_user_account(
        auth_user=request.state.jwt_payload, account_id=str(user_id)
    )


@business_account_router.delete(
    "/user/admin/{admin_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def deactivate_admin_account(request: Request, admin_id: uuid.UUID):
    return business_account_controller.deactivate_admin_account(
        auth_user=request.state.jwt_payload, account_id=str(admin_id)
    )


@business_account_router.post(
    "/user/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: SendOtpSchema):
    return business_account_controller.send_one_time_password(
        obj_data=payload.model_dump()
    )


@business_account_router.post(
    "/user/otp/confirm",
    response_model=ConfirmOtpResponseSchema,
    responses=query_responses,
)
def confirm_one_time_password(payload: ConfirmOtpSchema):
    return business_account_controller.confirm_one_time_password(
        obj_data=payload.model_dump()
    )

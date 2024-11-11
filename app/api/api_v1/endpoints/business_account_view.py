import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import HTMLResponse
from fastapi_pagination import Page, Params
from pydantic import EmailStr
from quantum_notify_auth.authentication import JwtAuthentication
from quantum_notify_auth.util import AccountRoleEnum

from app.controllers import BusinessAccountController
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
    BusinessAccountSchema,
    BusinessAdminAccountSchema,
    BusinessRegistrationApprovalSchema,
    BusinessRegistrationSchema,
    BusinessSchema,
    BusinessUpdateSchema,
    BusinessUserAccountSchema,
    BusinessUserLoginSchema,
    BusinessUserResetTemporalPasswordSchema,
    BusinessUserSchema,
    UserAccountIdSchema,
    UserAccountSchema,
    UserApiKeySchema,
    UserApiKeyStatusSchema,
    UserAuthTokenSchema,
    UserChangePasswordSchema,
    UserConfirmOtpResponseSchema,
    UserConfirmOtpSchema,
    UserRefreshTokenSchema,
    UserResetPasswordSchema,
    UserSendOtpSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses
from config import settings

business_account_router = APIRouter()
business_account_base_url = "/user/api/v1/business"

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
    dependencies=[Depends(JwtAuthentication())],
)
def get_business_accounts(
    business_id: uuid.UUID = "", pagination: Params = Depends()  # noqa
):
    return business_account_controller.get_accounts(
        page_params=pagination, business_id=str(business_id)
    )


@business_account_router.get(
    "/{business_id}/user",
    response_model=Page[BusinessUserSchema],
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def get_business_users_accounts(
    business_id: uuid.UUID,
    user_id: uuid.UUID = "",
    pagination: Params = Depends(),  # noqa
):
    return business_account_controller.get_users(
        page_params=pagination, business_id=str(business_id), user_id=str(user_id)
    )


@business_account_router.get(
    "/{business_id}/admin",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def get_business_admin_account(business_id: uuid.UUID):
    return business_account_controller.get_admin(business_id=str(business_id))


@business_account_router.post(
    "/registration",
    response_model=BusinessAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=AccountRoleEnum.super_admin.value)),
    ],
)
def register_business(payload: BusinessRegistrationSchema, request: Request):
    return business_account_controller.register(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
    )


@business_account_router.post(
    "/registration/request",
    response_model=BusinessAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def request_business_registration(payload: BusinessRegistrationSchema):
    return business_account_controller.register(
        obj_data=payload.model_dump(), auth_user=None
    )


@business_account_router.patch(
    "/registration/approval",
    response_model=BusinessAccountSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def approve_business_registration(
    payload: BusinessRegistrationApprovalSchema, request: Request
):
    return business_account_controller.registration_approval(
        auth_user=request.state.jwt_payload,
        obj_data=payload.model_dump(),
    )


@business_account_router.patch(
    "/{business_id}/update",
    response_model=BusinessAccountSchema,
    status_code=status.HTTP_200_OK,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=AccountRoleEnum.super_admin.value)),
    ],
)
def update_business(
    business_id: uuid.UUID, payload: BusinessUpdateSchema, request: Request
):
    return business_account_controller.update_business(
        obj_id=str(business_id),
        obj_data=payload.model_dump(),
    )


@business_account_router.post(
    "/{business_id}/admin",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def create_admin_account(
    business_id: uuid.UUID, payload: BusinessAdminAccountSchema, request: Request
):
    host_uri = (
        settings.host_uri
        or f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return business_account_controller.create_admin_account(
        auth_user=request.state.jwt_payload,
        business_id=str(business_id),
        obj_data=payload.model_dump(),
        verification_url=f"{host_uri}{business_account_base_url}/{business_id}/account/verify-email",
    )


@business_account_router.post(
    "/{business_id}/user",
    response_model=BusinessUserSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def create_user_account(
    business_id: uuid.UUID, payload: BusinessUserAccountSchema, request: Request
):
    host_uri = (
        settings.host_uri
        or f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return business_account_controller.create_user_account(
        auth_user=request.state.jwt_payload,
        business_id=str(business_id),
        obj_data=payload.model_dump(),
        verification_url=f"{host_uri}{business_account_base_url}/{business_id}/account/verify-email",
    )


@business_account_router.get(
    "/{business_id}/account/verify-email", responses=query_responses
)
def verify_account_email(business_id: uuid.UUID, token: str) -> HTMLResponse:
    result = business_account_controller.verify_email(
        token=token, business_id=business_id
    )
    return HTMLResponse(content=result, status_code=200)


@business_account_router.get(
    "/{business_id}/account/verify-phone",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def verify_account_phone(business_id: uuid.UUID, phone: str, otp: str):
    return business_account_controller.verify_phone(
        phone=phone, otp=otp, business_id=business_id
    )


@business_account_router.get(
    "/{business_id}/account/email-verification",
    response_model=UserAccountSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def resend_email_verification(business_id: uuid.UUID, request: Request):
    host_uri = (
        settings.host_uri
        or f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    return business_account_controller.send_email_verification_link(
        auth_user=request.state.jwt_payload,
        verification_url=f"{host_uri}{business_account_base_url}/{business_id}/account/verify-email",
    )


@business_account_router.post(
    "/account/login", response_model=UserAuthTokenSchema, responses=query_responses
)
def account_login(payload: BusinessUserLoginSchema):
    return business_account_controller.login(obj_data=payload.model_dump())


@business_account_router.post(
    "/account/refresh-token",
    response_model=UserAuthTokenSchema,
    responses=query_responses,
)
def refresh_access_token(payload: UserRefreshTokenSchema):
    return business_account_controller.refresh_token(obj_data=payload.model_dump())


@business_account_router.patch(
    "/account/apikey/generate",
    response_model=UserApiKeySchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def generate_api_key(request: Request) -> dict:
    return business_account_controller.generate_api_key(
        auth_user=request.state.jwt_payload
    )


@business_account_router.get(
    "/account/apikey/{apikey}",
    response_model=UserAccountSchema,
    responses=query_responses,
)
def get_account_by_apikey(apikey: str):
    return business_account_controller.get_account_by_api_key(api_key=apikey)


@business_account_router.patch(
    "/account/apikey/toggle-status",
    response_model=UserApiKeyStatusSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def toggle_apikey_status(request: Request):
    return business_account_controller.toggle_api_key_status(
        auth_user=request.state.jwt_payload
    )


@business_account_router.post(
    "/account/password/reset-temporal",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_temporal_password(payload: BusinessUserResetTemporalPasswordSchema) -> dict:
    return business_account_controller.reset_temporal_password(
        obj_data=payload.model_dump()
    )


@business_account_router.get(
    "/account/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(email: EmailStr):
    return business_account_controller.reset_password_request(email=email)


@business_account_router.post(
    "/account/password/reset",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password(payload: UserResetPasswordSchema) -> dict:
    return business_account_controller.reset_password(obj_data=payload.model_dump())


@business_account_router.get(
    "/account/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def change_password_request(request: Request):
    return business_account_controller.change_password_request(
        auth_user=request.state.jwt_payload
    )


@business_account_router.post(
    "/account/password/change",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def change_password(payload: UserChangePasswordSchema, request: Request):
    return business_account_controller.change_password(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@business_account_router.delete(
    "/account/user/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def deactivate_user_account(request: Request, user_id: uuid.UUID):
    return business_account_controller.deactivate_user_account(
        auth_user=request.state.jwt_payload, account_id=str(user_id)
    )


@business_account_router.delete(
    "/account/admin/{admin_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[Depends(JwtAuthentication())],
)
def deactivate_admin_account(request: Request, admin_id: uuid.UUID):
    return business_account_controller.deactivate_admin_account(
        auth_user=request.state.jwt_payload, account_id=str(admin_id)
    )


@business_account_router.post(
    "/account/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: UserSendOtpSchema):
    return business_account_controller.send_one_time_password(
        obj_data=payload.model_dump()
    )


@business_account_router.post(
    "/account/otp/confirm",
    response_model=UserConfirmOtpResponseSchema,
    responses=query_responses,
)
def confirm_one_time_password(payload: UserConfirmOtpSchema):
    return business_account_controller.confirm_one_time_password(
        obj_data=payload.model_dump()
    )
